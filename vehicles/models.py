"""Domain model for Vehicles.

Represents a physical vehicle that may optionally be linked to a Driver and
used for fulfilling Orders.
"""

from django.db import models
from drivers.models import Driver


class Vehicle(models.Model):
    """A transport vehicle which can be assigned to orders."""

    class VehicleType(models.TextChoices):
        VAN = "van", "Van"
        TRUCK = "truck", "Truck"
        BIKE = "bike", "Bike"
        CAR = "car", "Car"

    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        BUSY = "busy", "Busy"
        OFF = "off", "Out of Service"

    name = models.CharField(
        max_length=100,
        help_text="Human-readable name, e.g., 'Blue Van #2'.",
    )
    plate_number = models.CharField(
        max_length=20,
        unique=True,
        help_text="Vehicle registration / plate number.",
    )
    vehicle_type = models.CharField(
        max_length=20,
        choices=VehicleType.choices,
        default=VehicleType.VAN,
        help_text="Type of vehicle (van, truck, bike, car).",
    )
    capacity_kg = models.PositiveIntegerField(
        default=1000,
        help_text="Maximum cargo weight in kilograms.",
    )

    cost_per_km = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1.00,
        help_text="Tariff (currency per kilometer), e.g., 1.50.",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
        help_text="Operational status.",
    )

    location_x = models.FloatField(
        default=0.0,
        help_text="Current X coordinate for assignment distance calculation.",
    )
    location_y = models.FloatField(
        default=0.0,
        help_text="Current Y coordinate for assignment distance calculation.",
    )

    driver = models.OneToOneField(
        Driver,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="vehicle",
        help_text="Driver assigned to operate this vehicle (optional).",
    )

    class Meta:
        verbose_name = "Vehicle"
        verbose_name_plural = "Vehicles"
        ordering = ("id",)
        indexes = [
            models.Index(fields=["vehicle_type"], name="vehicle_type_idx"),
            models.Index(fields=["status"], name="vehicle_status_idx"),
            models.Index(fields=["capacity_kg"], name="vehicle_capacity_idx"),
        ]

    def __str__(self):
        return f"{self.name} [{self.plate_number}]"
