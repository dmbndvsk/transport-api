from django.contrib import admin
from .models import Vehicle


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "plate_number", "vehicle_type",
                    "capacity_kg", "status", "driver")
    list_filter = ("vehicle_type", "status")
    search_fields = ("name", "plate_number")
