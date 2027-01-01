"""Smoke-test the generated OpenAPI Python SDK against a running backend."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "car_rental_sdk"))

# Imports follow sys.path setup so the generated SDK can be loaded locally.
from car_rental_sdk.api.cars_api import CarsApi  # noqa: E402
from car_rental_sdk import ApiClient, Configuration  # noqa: E402


def main() -> None:
    configuration = Configuration(host="http://localhost:8000")
    with ApiClient(configuration) as client:
        api = CarsApi(client)
        cars = api.list_available_cars_cars_get()
        print(f"SDK listed {len(cars)} available car(s)")
        for car in cars:
            print(f"- {car.id}: {car.make} {car.model} ({car.year})")


if __name__ == "__main__":
    main()
