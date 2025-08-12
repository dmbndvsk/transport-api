import logging

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets

from .models import Vehicle
from .serializers import VehicleSerializer

logger = logging.getLogger("vehicles")


class VehicleViewSet(viewsets.ModelViewSet):
    """
    CRUD for vehicles with filtering, search and ordering.
    """
    queryset = Vehicle.objects.all().order_by("id")
    serializer_class = VehicleSerializer

    filter_backends = [DjangoFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["vehicle_type", "status", "capacity_kg"]
    search_fields = ["name", "plate_number"]
    ordering_fields = ["capacity_kg", "id"]

    # Helpers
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
                          "Create vehicle", payload=request.data)
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        self._log_request(
            request, logging.INFO, f"Update vehicle #{kwargs.get('pk')}", payload=request.data
        )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        self._log_request(request, logging.WARNING,
                          f"Delete vehicle #{kwargs.get('pk')}")
        return super().destroy(request, *args, **kwargs)
