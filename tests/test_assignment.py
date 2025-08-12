import math
from decimal import Decimal

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from drivers.models import Driver
from orders.models import AssignmentLog, Order
from vehicles.models import Vehicle


pytestmark = pytest.mark.django_db


def euclid(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def test_assign_optimal_vehicle_creates_log_and_minimal_response():
    client = APIClient()

    # Arrange: driver, vehicles, order near the first vehicle
    driver = Driver.objects.create(name="John Doe", status="available")

    v1 = Vehicle.objects.create(
        name="Truck #A",
        plate_number="ABC-123",
        vehicle_type="truck",
        capacity_kg=2000,
        cost_per_km=Decimal("2.00"),
        status="available",
        location_x=1.0,
        location_y=0.0,
        driver=driver,
    )
    v2 = Vehicle.objects.create(
        name="Van #B",
        plate_number="XYZ-999",
        vehicle_type="van",
        capacity_kg=3000,
        cost_per_km=Decimal("1.20"),
        status="available",
        location_x=10.0,
        location_y=0.0,
    )

    order = Order.objects.create(
        customer_name="Acme",
        pickup_address="Dock A",
        pickup_x=0.0,
        pickup_y=0.0,
        weight_kg=100,
        status=Order.Status.PENDING,
    )

    url = reverse("order-assign-optimal-vehicle", args=[order.id])
    resp = client.post(url, format="json")
    assert resp.status_code == 200, resp.content
    data = resp.json()

    # Assert minimal response
    assert set(data.keys()) == {
        "assigned_vehicle",
        "assigned_driver",
        "estimated_cost",
        "distance_km",
        "reasoning",
    }
    assert data["assigned_vehicle"] == "ABC-123"
    assert data["assigned_driver"] == "John Doe"

    expected_distance = round(
        euclid((v1.location_x, v1.location_y), (order.pickup_x, order.pickup_y)), 2)
    expected_cost = round(expected_distance * float(v1.cost_per_km), 2)

    assert data["distance_km"] == expected_distance
    assert data["estimated_cost"] == expected_cost
    assert "Selected truck ABC-123: closest available" in data["reasoning"]

    # Side-effects
    order.refresh_from_db()
    v1.refresh_from_db()
    driver.refresh_from_db()

    assert order.status == Order.Status.ASSIGNED
    assert order.assigned_vehicle_id == v1.id
    assert v1.status == Vehicle.Status.BUSY
    assert driver.status == "busy"

    # Log created
    logs = AssignmentLog.objects.filter(order=order)
    assert logs.count() == 1
    log = logs.first()
    assert math.isclose(log.distance, expected_distance, rel_tol=1e-6)
    assert log.capacity_margin == (v1.capacity_kg - order.weight_kg)
    assert "min distance" in log.reasoning.lower()


def test_assign_optimal_vehicle_no_suitable_vehicle_returns_409():
    client = APIClient()

    Vehicle.objects.create(
        name="Tiny Bike",
        plate_number="BIKE-1",
        vehicle_type="bike",
        capacity_kg=10,
        cost_per_km=Decimal("0.60"),
        status="available",
        location_x=0.0,
        location_y=0.0,
    )

    order = Order.objects.create(
        customer_name="Heavy Inc",
        pickup_address="Warehouse",
        pickup_x=0.0,
        pickup_y=0.0,
        weight_kg=9999,
        status=Order.Status.PENDING,
    )

    url = reverse("order-assign-optimal-vehicle", args=[order.id])
    resp = client.post(url, format="json")
    assert resp.status_code == 409
    assert resp.json()["detail"] == "No suitable vehicles found."


def test_assign_optimal_vehicle_already_assigned_returns_400():
    client = APIClient()

    v = Vehicle.objects.create(
        name="Van",
        plate_number="V-1",
        vehicle_type="van",
        capacity_kg=1200,
        cost_per_km=Decimal("1.20"),
        status="available",
        location_x=0.0,
        location_y=0.0,
    )
    order = Order.objects.create(
        customer_name="Acme",
        pickup_address="Dock",
        pickup_x=0.0,
        pickup_y=0.0,
        weight_kg=100,
        status=Order.Status.ASSIGNED,
        assigned_vehicle=v,
    )

    url = reverse("order-assign-optimal-vehicle", args=[order.id])
    resp = client.post(url, format="json")
    assert resp.status_code == 400
    assert resp.json()["detail"] == "Order is not pending."
