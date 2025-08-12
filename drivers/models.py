"""Domain model for Drivers."""

from django.db import models


class Driver(models.Model):
    """Represents a human driver who may be assigned to a vehicle."""

    STATUS_CHOICES = [
        ("available", "Available"),
        ("busy", "Busy"),
        ("off", "Off Duty"),
    ]

    name = models.CharField(
        max_length=100,
        help_text="Full name of the driver."
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="available",
        help_text="Availability status of the driver."
    )

    class Meta:
        verbose_name = "Driver"
        verbose_name_plural = "Drivers"
        ordering = ("id",)
        indexes = [
            models.Index(fields=["status"], name="driver_status_idx"),
        ]

    def __str__(self):
        return f"{self.name} ({self.status})"
