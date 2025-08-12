from django.core.management.base import BaseCommand
from vehicles.models import Vehicle


TARIFF = {
    "bike": 0.60,
    "car": 1.00,
    "van": 1.20,
    "truck": 2.50,
}

SEED = [
    {
        "name": "Blue Van #1",
        "plate_number": "BA-1234-AA",
        "vehicle_type": "van",
        "capacity_kg": 1200,
        "status": "available",
        "location_x": 9.65,
        "location_y": -44.92,
    },
    {
        "name": "Green Truck #1",
        "plate_number": "BA-5678-BB",
        "vehicle_type": "truck",
        "capacity_kg": 5000,
        "status": "available",
        "location_x": -9.42,
        "location_y": -46.23,
    },
    {
        "name": "City Bike #1",
        "plate_number": "BA-9012-CC",
        "vehicle_type": "bike",
        "capacity_kg": 20,
        "status": "available",
        "location_x": 15.10,
        "location_y": 7.50,
    },
    {
        "name": "Service Car #1",
        "plate_number": "BA-3456-DD",
        "vehicle_type": "car",
        "capacity_kg": 300,
        "status": "available",
        "location_x": -20.0,
        "location_y": 10.0,
    },
    {
        "name": "Blue Van #2",
        "plate_number": "BA-3333-EE",
        "vehicle_type": "van",
        "capacity_kg": 1000,
        "status": "available",
        "location_x": 10.99,
        "location_y": -43.61,
    },
]


class Command(BaseCommand):
    help = "Seed demo vehicles with cost_per_km"

    def handle(self, *args, **options):
        created = 0
        for row in SEED:
            cpk = TARIFF[row["vehicle_type"]]
            obj, is_created = Vehicle.objects.update_or_create(
                plate_number=row["plate_number"],
                defaults={
                    **row,
                    "cost_per_km": cpk,
                },
            )
            created += 1 if is_created else 0

        self.stdout.write(self.style.SUCCESS(
            f"Seeded vehicles (created: {created}, total: {Vehicle.objects.count()})"))
