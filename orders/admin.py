from django.contrib import admin
from .models import Order, AssignmentLog


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "status",
                    "weight_kg", "assigned_vehicle", "created_at")
    list_filter = ("status",)
    search_fields = ("customer_name", "pickup_address")


@admin.register(AssignmentLog)
class AssignmentLogAdmin(admin.ModelAdmin):
    list_display = ("id", "order", "vehicle", "distance",
                    "capacity_margin", "created_at")
    search_fields = ("reasoning",)
