# Transport API

Minimal Django REST API for managing **drivers**, **vehicles**, and **orders** with an **"assign optimal vehicle"** action based on Euclidean distance and capacity checks.
Includes OpenAPI documentation, demo data seeding commands and extended action logging to `transport_api.log`.

---

## Tech Stack

- Python 3.12 (supports 3.10+)
- Django 5.2, Django REST Framework
- drf-spectacular (OpenAPI schema + Swagger UI)
- django-filter (filtering and search)
- SQLite for local development (easily swappable for PostgreSQL, MySQL, etc.)

---

## Project Structure

```
config/       # Django project settings
drivers/      # Driver model, CRUD, logic, seeding
vehicles/     # Vehicle model, CRUD, filtering, logic, seeding
orders/       # Order model, CRUD, assignment logic, logs, seeding
tests/        # Pytest suite for assignment logic
```

---

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
```

---

## Run

```bash
python manage.py runserver
```

- Swagger UI → http://127.0.0.1:8000/api/docs/
- OpenAPI JSON → http://127.0.0.1:8000/api/schema/

---

## Seed Demo Data

```bash
python manage.py seed_demo
```

(Calls `seed_drivers`, `seed_vehicles`, `seed_orders` internally.)

---

## API Overview

**Base path:** `/api/`

### Drivers

- `GET /api/drivers/`
- `POST /api/drivers/`
- `GET /api/drivers/{id}/`
- `PATCH/PUT /api/drivers/{id}/`
- `DELETE /api/drivers/{id}/`

### Vehicles

- `GET /api/vehicles/` — supports filters:
  - `?vehicle_type=van|truck|bike|car`
  - `?status=available|busy|off`
  - `?capacity_kg=...`
- Search: `?search=Van` — by `name` or `plate_number`
- Ordering: `?ordering=capacity_kg` or `?ordering=-capacity_kg`
- `POST/GET/PUT/PATCH/DELETE /api/vehicles/{id}/`

### Orders

- `GET /api/orders/`
- `POST /api/orders/`
- `PATCH/PUT /api/orders/{id}/`
- `DELETE /api/orders/{id}/`
- `POST /api/orders/{id}/assign-optimal-vehicle/`
- `GET /api/orders/{id}/assignment-logs/`

---

## Assignment Logic

- Eligible vehicles: `status=available` and `capacity_kg >= weight_kg`
- If vehicle has a driver, driver must also be `available`
- Score by **Euclidean distance** from vehicle (x, y) to order pickup (x, y)
- Tie-break: prefer larger capacity margin (`capacity_kg - weight_kg`)
- On success:
  - Order → `assigned`, Vehicle → `busy`, Driver → `busy`
  - An `AssignmentLog` record is created with details (distance, margin, reasoning)
  - All actions are logged to `transport_api.log`

---

## Curl Examples

```bash
# List vehicles
curl http://127.0.0.1:8000/api/vehicles/

# Filter by type
curl "http://127.0.0.1:8000/api/vehicles/?vehicle_type=van"

# Create order
curl -X POST http://127.0.0.1:8000/api/orders/   -H "Content-Type: application/json"   -d '{"customer_name":"Test Co","pickup_address":"Dock","pickup_x":1.0,"pickup_y":2.0,"weight_kg":300}'

# Assign optimal vehicle
curl -X POST http://127.0.0.1:8000/api/orders/1/assign-optimal-vehicle/

# View assignment logs
curl http://127.0.0.1:8000/api/orders/1/assignment-logs/
```

---

## Tests

```bash
pip install pytest pytest-django
pytest -v
```

Covers:

- Successful assignment picks closest eligible vehicle, updates order/vehicle/driver, and creates a log
- No suitable vehicle → HTTP 409
- Re-assigning an already assigned order → HTTP 400
