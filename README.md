# Car Rental System

Intern coding challenge: a FastAPI + SQLite car rental service with date-overlap checks, a React frontend, and a generated Python SDK.

A car can be booked only when it is free for the requested dates. Overlapping rentals for the same car are rejected. Cancelling a rental frees those dates. If every car is booked for the period, new rental requests are rejected.

## Requirements

- Python 3.13
- Node.js 18+
- Java 17+ (only needed to generate the SDK)

Docker is not used.

## Project layout

- `app/` FastAPI application
- `alembic/` database migrations
- `frontend/` React client (Axios)
- `car_rental_sdk/` generated Python SDK
- `tests/` backend unit tests
- `seed_data.sql` sample data
- `setupdev.bat` / `runapplication.bat` Windows scripts from the brief
- `setupdev.sh` / `runapplication.sh` macOS/Linux equivalents

## Setup

### Windows

```bat
setupdev.bat
```

### macOS / Linux

```bash
chmod +x setupdev.sh runapplication.sh
./setupdev.sh
```

Manual setup:

```bash
python3.13 -m venv env
source env/bin/activate
pip install -r requirements.txt
alembic upgrade head
python scripts/seed_if_empty.py
cd frontend
npm install
```

## Run

### Windows

```bat
runapplication.bat
```

### macOS / Linux

```bash
./runapplication.sh
```

Or start each part separately:

```bash
source env/bin/activate
python main.py
```

```bash
cd frontend
npm start
```

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json
- Frontend: http://localhost:3000

## OpenAPI

The API is described by an OpenAPI 3.1 document generated from the FastAPI route and Pydantic models.

- Spec: http://localhost:8000/openapi.json
- Interactive docs: http://localhost:8000/docs
- Alternate docs: http://localhost:8000/redoc

Each operation has a summary, description, tags, request/response schemas, and documented 4xx/5xx errors. Validation failures use the standard `HTTPValidationError` payload. Business-rule failures such as overlapping rentals return `ErrorResponse`.

## API

| Method | Path | Description |
| --- | --- | --- |
| POST | `/cars/` | Add a new car |
| GET | `/cars/` | List cars available for a date window |
| GET | `/cars/{car_id}` | Retrieve car details |
| POST | `/cars/{car_id}/rent` | Rent a car for a period |
| GET | `/rentals/` | List rentals (used by the cancel UI) |
| DELETE | `/rentals/{rental_id}` | Cancel a rental |
| GET | `/stats/` | Fleet availability and rental chart data |
| GET | `/events` | Server-sent events for live availability updates |

`GET /cars/` accepts optional `start_date` and `end_date` query parameters. If they are omitted, the API returns cars that are available right now.

Rent request body:

```json
{
  "user_name": "Ada Lovelace",
  "start_date": "2026-12-30T10:00:00",
  "end_date": "2027-01-02T10:00:00"
}
```

Bookings use half-open intervals, so a rental that ends at `10:00` and another that starts at `10:00` do not overlap.

## Tests

```bash
source env/bin/activate
pytest
```

## Code style

Python is formatted with Black at 88 columns (`pyproject.toml`). The frontend is formatted with Prettier (`frontend/.prettierrc`). Public modules and functions include short docstrings for the availability rules, dependency injection, and API helpers.

## Generate the Python SDK

Start the backend first, then:

```bash
npm install -g @openapitools/openapi-generator-cli
openapi-generator-cli generate -i http://localhost:8000/openapi.json -g python -o car_rental_sdk
```

Example usage:

Install the generated client dependencies, then run:

```bash
pip install -r car_rental_sdk/requirements.txt
python scripts/sdk_smoke.py
```

```python
from car_rental_sdk.api.cars_api import CarsApi
from car_rental_sdk import ApiClient, Configuration

configuration = Configuration(host="http://localhost:8000")
client = ApiClient(configuration)
api = CarsApi(client)
result = api.list_available_cars_cars_get()
print(result)
```

## Dependency injection

Database access is injected per request:

1. `get_db()` opens a SQLAlchemy session and closes it after the request.
2. `get_rental_service()` receives that session through `Depends(get_db)`.
3. Route handlers receive `RentalService` through `Depends(get_rental_service)`.

Tests replace `get_db` with an in-memory session using FastAPI dependency overrides.

## Availability rules

- A car can be rented only if it has no overlapping rental for the requested dates.
- The same car cannot have two overlapping rentals.
- Cancelling a rental deletes it, so the car becomes available for those dates.
- If every car is rented for the requested period, the API returns `409`.
- `cars.available` is refreshed after rent and cancel. Date overlap is the source of truth for booking.

## Bonus features

- Live updates over Server-Sent Events (`/events`), with a 4-second poll as backup.
- Fleet charts for availability, daily rates, rental counts, and utilization.
