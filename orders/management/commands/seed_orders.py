from django.core.management.base import BaseCommand
from orders.models import Order
from random import randint, random, choice


class Command(BaseCommand):
    help = "Seed database with sample orders"

    def handle(self, *args, **kwargs):
        names = ["Acme Corp", "Globex", "Initech",
                 "Umbrella", "Wayne Enterprises"]
        for i in range(5):
            Order.objects.create(
                customer_name=choice(names),
                pickup_address=f"Pickup point #{i+1}",
                pickup_x=randint(-50, 50) + random(),
                pickup_y=randint(-50, 50) + random(),
                weight_kg=choice([20, 100, 300, 800, 1500, 4000]),
            )
        self.stdout.write(self.style.SUCCESS("Seeded orders successfully"))
