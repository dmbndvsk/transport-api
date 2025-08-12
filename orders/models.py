"""Domain models for Orders and Assignment history.

This module defines:
- Order: a customer order with pickup coordinates and weight.
- AssignmentLog: immutable history entries explaining vehicle assignment decisions.
"""

from django.db import models
from vehicles.models import Vehicle


class Order(models.Model):
    """Customer order which can be assigned to an available vehicle."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ASSIGNED = "assigned", "Assigned"
        COMPLETED = "completed", "Completed"

    customer_name = models.CharField(
        max_length=100,
        help_text="Customer or company name.",
    )
    pickup_address = models.CharField(
        max_length=255,
        help_text="Human-readable pickup address.",
    )
    # Coordinates used for distance calculation (simple Euclidean metric).
    pickup_x = models.FloatField(help_text="Pickup X coordinate.")
    pickup_y = models.FloatField(help_text="Pickup Y coordinate.")

    weight_kg = models.PositiveIntegerField(
        help_text="Total shipment weight in kilograms.",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        help_text="Order processing status.",
    )

    assigned_vehicle = models.ForeignKey(
        Vehicle,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="orders",
        help_text="Vehicle assigned to this order (if any).",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Creation timestamp (UTC).",
    )

    class Meta:
        verbose_name = "Order"
        verbose_name_plural = "Orders"
        ordering = ("-created_at",)
        # Helpful indexes for common queries and listings
        indexes = [
            models.Index(fields=["status"], name="order_status_idx"),
            models.Index(fields=["created_at"], name="order_created_idx"),
            models.Index(fields=["assigned_vehicle"],
                         name="order_assigned_vehicle_idx"),
        ]

    def __str__(self) -> str:
        return f"Order #{self.pk} for {self.customer_name} ({self.status})"


class AssignmentLog(models.Model):
    """Immutable log entry describing why/when a vehicle was assigned to an order."""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="assignment_logs",
        help_text="Order this log entry belongs to.",
    )
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.CASCADE,
        help_text="Vehicle selected during assignment.",
    )
    distance = models.FloatField(
        help_text="Euclidean distance from vehicle to pickup point at decision time.",
    )
    capacity_margin = models.IntegerField(
        help_text="vehicle.capacity_kg - order.weight_kg at decision time.",
    )
    reasoning = models.TextField(
        help_text="Short explanation of why this vehicle was picked.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Creation timestamp (UTC).",
    )

    class Meta:
        verbose_name = "Assignment log"
        verbose_name_plural = "Assignment logs"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["order"], name="alog_order_idx"),
            models.Index(fields=["created_at"], name="alog_created_idx"),
            models.Index(fields=["order", "created_at"],
                         name="alog_order_created_idx"),
        ]

    def __str__(self) -> str:
        return f"AssignmentLog #{self.pk} (order={self.order_id}, vehicle={self.vehicle_id})"
