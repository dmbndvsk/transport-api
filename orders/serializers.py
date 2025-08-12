from rest_framework import serializers
from .models import Order, AssignmentLog
from vehicles.serializers import VehicleSerializer
from vehicles.models import Vehicle


class OrderSerializer(serializers.ModelSerializer):
    """
    Serializer for Order model.

    - Provides a read-only nested representation of the assigned vehicle.
    - Allows optional manual assignment via `assigned_vehicle_id` in CRUD endpoints.
    - Validates that manually assigned vehicles have enough capacity for the order.
    """
    assigned_vehicle = VehicleSerializer(
        read_only=True, help_text="Nested vehicle object currently assigned to this order.")
    assigned_vehicle_id = serializers.PrimaryKeyRelatedField(
        queryset=Vehicle.objects.all(),
        source="assigned_vehicle",
        write_only=True,
        required=False,
        allow_null=True,
        help_text="ID of a vehicle to assign manually during order creation/update."
    )

    class Meta:
        model = Order
        fields = "__all__"
        read_only_fields = ("created_at",)
        extra_kwargs = {
            "customer_name": {"help_text": "Name of the customer placing the order."},
            "pickup_address": {"help_text": "Address where the order should be picked up."},
            "pickup_x": {"help_text": "X coordinate of pickup location."},
            "pickup_y": {"help_text": "Y coordinate of pickup location."},
            "weight_kg": {"help_text": "Weight of the order in kilograms."},
            "status": {"help_text": "Order status: pending, assigned, completed."}
        }

    def validate(self, attrs):
        """
        If `assigned_vehicle` is provided manually via CRUD, ensure it has enough capacity.
        """
        vehicle: Vehicle | None = attrs.get("assigned_vehicle")
        weight = attrs.get("weight_kg", getattr(
            self.instance, "weight_kg", None))

        if vehicle and weight is not None and vehicle.capacity_kg < weight:
            raise serializers.ValidationError(
                "Assigned vehicle capacity is insufficient for this order."
            )
        return attrs


class AssignmentLogSerializer(serializers.ModelSerializer):
    """
    Serializer for AssignmentLog model.

    - Returns all log details for order assignment history.
    - All fields are read-only except for `order` and `vehicle` (set by backend logic).
    """
    class Meta:
        model = AssignmentLog
        fields = "__all__"
        read_only_fields = ("created_at",)
        extra_kwargs = {
            "distance": {"help_text": "Calculated Euclidean distance between vehicle and order pickup point."},
            "capacity_margin": {"help_text": "Vehicle capacity minus order weight, in kilograms."},
            "reasoning": {"help_text": "Explanation of why this vehicle was selected."}
        }
