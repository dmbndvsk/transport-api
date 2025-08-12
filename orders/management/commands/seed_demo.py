from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = "Seed demo data: drivers, vehicles, orders"

    def handle(self, *args, **kwargs):
        call_command("seed_drivers")
        call_command("seed_vehicles")
        call_command("seed_orders")
        self.stdout.write(self.style.SUCCESS(
            "Seeded demo data (drivers, vehicles, orders)."))
