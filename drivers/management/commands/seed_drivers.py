from django.core.management.base import BaseCommand
from drivers.models import Driver


class Command(BaseCommand):
    help = "Seed database with sample drivers"

    def handle(self, *args, **kwargs):
        sample_drivers = [
            "John Smith",
            "Alice Johnson",
            "Bob Williams",
            "Emma Brown",
            "Michael Davis",
        ]
        for name in sample_drivers:
            Driver.objects.get_or_create(name=name, status="available")
        self.stdout.write(self.style.SUCCESS("Seeded drivers successfully"))
