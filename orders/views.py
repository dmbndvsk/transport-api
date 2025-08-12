import logging
from math import hypot

from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiExample, OpenApiResponse, extend_schema

from .models import AssignmentLog, Order
from .serializers import AssignmentLogSerializer, OrderSerializer
from vehicles.models import Vehicle

logger = logging.getLogger("orders")


class OrderViewSet(viewsets.ModelViewSet):
    """
    CRUD for orders + custom actions:
    - assign-optimal-vehicle: pick the closest suitable vehicle (returns minimal response per spec)
    - assignment-logs: view assignment history
    """
    queryset = Order.objects.all().order_by("-created_at")
    serializer_class = OrderSerializer

    # --------- helpers ---------
    def _client_ip(self, request):
        xfwd = request.META.get("HTTP_X_FORWARDED_FOR")
        if xfwd:
            return xfwd.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")

    def _log_request(self, request, level=logging.INFO, message="", **extra):
        logger.log(
            level,
            "%s %s from %s - %s | extra=%s",
            request.method,
            request.get_full_path(),
            self._client_ip(request),
            message,
            extra if extra else {},
        )

    # CRUD
    def create(self, request, *args, **kwargs):
        self._log_request(request, logging.INFO,
                          "Create order", payload=request.data)
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        self._log_request(
            request, logging.INFO, f"Update order #{kwargs.get('pk')}", payload=request.data)
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        self._log_request(request, logging.WARNING,
                          f"Delete order #{kwargs.get('pk')}")
        return super().destroy(request, *args, **kwargs)

    # Assign-optimal-vehicle
    @extend_schema(
        operation_id="assignOptimalVehicle",
        description=(
            "Assigns the closest suitable vehicle based on Euclidean distance and capacity. "
        ),
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Assignment succeeded (minimal payload).",
                examples=[
                    OpenApiExample(
                        "Expected Response",
                        value={
                            "assigned_vehicle": "ABC-123",
                            "assigned_driver": "John Doe",
                            "estimated_cost": 150.00,
                            "distance_km": 12.5,
                            "reasoning": "Selected truck ABC-123: closest available (12.5km), adequate capacity",
                        },
                    )
                ],
            ),
            400: OpenApiResponse(description="Order is not pending."),
            409: OpenApiResponse(description="No suitable vehicles found."),
        },
    )
    @action(detail=True, methods=["post"], url_path="assign-optimal-vehicle")
    def assign_optimal_vehicle(self, request, pk=None):
        order = self.get_object()
        self._log_request(request, logging.INFO,
                          f"Assign optimal vehicle for order #{order.id}")

        if order.status != Order.Status.PENDING:
            self._log_request(request, logging.WARNING,
                              f"Order #{order.id} is not pending", status=order.status)
            return Response({"detail": "Order is not pending."}, status=status.HTTP_400_BAD_REQUEST)

        # Eligibility
        candidates_qs = Vehicle.objects.select_related("driver").filter(
            status=Vehicle.Status.AVAILABLE,
            capacity_kg__gte=order.weight_kg,
        )
        candidates = [
            v for v in candidates_qs
            if (v.driver is None or getattr(v.driver, "status", "available") == "available")
        ]

        if not candidates:
            self._log_request(request, logging.WARNING,
                              f"No suitable vehicles for order #{order.id}")
            return Response({"detail": "No suitable vehicles found."}, status=status.HTTP_409_CONFLICT)

        # Score by distance
        scored = []
        for v in candidates:
            dist = hypot(v.location_x - order.pickup_x,
                         v.location_y - order.pickup_y)  # 1 unit == 1 km
            margin = int(v.capacity_kg - order.weight_kg)
            scored.append((dist, margin, v))
        scored.sort(key=lambda t: (t[0], -t[1]))

        best_dist_km, best_margin, best_vehicle = scored[0]
        self._log_request(
            request,
            logging.INFO,
            f"Selected vehicle #{best_vehicle.id} for order #{order.id}",
            distance=round(best_dist_km, 3),
            margin=best_margin,
            vehicle_type=best_vehicle.vehicle_type,
        )

        # Persist side-effects
        with transaction.atomic():
            AssignmentLog.objects.create(
                order=order,
                vehicle=best_vehicle,
                distance=best_dist_km,
                capacity_margin=best_margin,
                reasoning=f"Chosen by min distance. Distance={best_dist_km:.3f}, capacity_margin={best_margin}.",
            )
            order.assigned_vehicle = best_vehicle
            order.status = Order.Status.ASSIGNED
            order.save(update_fields=["assigned_vehicle", "status"])

            best_vehicle.status = Vehicle.Status.BUSY
            best_vehicle.save(update_fields=["status"])

            if best_vehicle.driver and best_vehicle.driver.status == "available":
                best_vehicle.driver.status = "busy"
                best_vehicle.driver.save(update_fields=["status"])

        # Minimal response per spec
        distance_km = round(float(best_dist_km), 2)
        estimated_cost = round(
            distance_km * float(best_vehicle.cost_per_km), 2)
        vt = (best_vehicle.get_vehicle_type_display()
              or best_vehicle.vehicle_type).lower()
        plate = best_vehicle.plate_number
        assigned_driver = best_vehicle.driver.name if best_vehicle.driver else None

        payload = {
            "assigned_vehicle": plate,
            "assigned_driver": assigned_driver,
            "estimated_cost": estimated_cost,
            "distance_km": distance_km,
            "reasoning": f"Selected {vt} {plate}: closest available ({distance_km}km), adequate capacity",
        }
        return Response(payload, status=status.HTTP_200_OK)

    # Assignment-logs
    @extend_schema(
        operation_id="getAssignmentLogs",
        description="Returns assignment history for the given order.",
        responses={200: AssignmentLogSerializer(many=True)},
    )
    @action(detail=True, methods=["get"], url_path="assignment-logs")
    def assignment_logs(self, request, pk=None):
        self._log_request(request, logging.INFO,
                          f"Fetch assignment logs for order #{pk}")
        order = self.get_object()
        logs = order.assignment_logs.select_related(
            "vehicle").order_by("-created_at")

        page = self.paginate_queryset(logs)
        if page is not None:
            serializer = AssignmentLogSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = AssignmentLogSerializer(logs, many=True)
        return Response(serializer.data)
