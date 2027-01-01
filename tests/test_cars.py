"""Tests for car CRUD, availability listing, and OpenAPI docs."""

from fastapi.testclient import TestClient


def test_add_car(client: TestClient) -> None:
    response = client.post(
        "/cars/",
        json={"make": "Honda", "model": "Civic", "year": 2021, "daily_rate": 40.0},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["make"] == "Honda"
    assert data["available"] is True


def test_add_car_rejects_invalid_rate(client: TestClient) -> None:
    response = client.post(
        "/cars/",
        json={"make": "Honda", "model": "Civic", "year": 2021, "daily_rate": 0},
    )
    assert response.status_code == 422


def test_get_car_details(client: TestClient, sample_car: dict) -> None:
    response = client.get(f"/cars/{sample_car['id']}")
    assert response.status_code == 200
    assert response.json()["model"] == "Camry"


def test_get_car_not_found(client: TestClient) -> None:
    response = client.get("/cars/999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_list_available_cars_without_dates_returns_currently_free_cars(
    client: TestClient, sample_car: dict
) -> None:
    listed = client.get("/cars/")
    assert listed.status_code == 200
    ids = [car["id"] for car in listed.json()]
    assert sample_car["id"] in ids


def test_list_available_cars_rejects_inverted_dates(client: TestClient) -> None:
    response = client.get(
        "/cars/",
        params={
            "start_date": "2027-01-03T10:00:00",
            "end_date": "2027-01-01T10:00:00",
        },
    )
    assert response.status_code == 400
    assert "end_date" in response.json()["detail"]


def test_list_available_cars_excludes_overlapping_rental(
    client: TestClient, sample_car: dict
) -> None:
    second = client.post(
        "/cars/",
        json={"make": "Ford", "model": "Focus", "year": 2020, "daily_rate": 38.0},
    ).json()

    rent = client.post(
        f"/cars/{sample_car['id']}/rent",
        json={
            "user_name": "Ada",
            "start_date": "2026-12-30T10:00:00",
            "end_date": "2027-01-02T10:00:00",
        },
    )
    assert rent.status_code == 201

    listed = client.get(
        "/cars/",
        params={
            "start_date": "2026-12-31T10:00:00",
            "end_date": "2027-01-01T10:00:00",
        },
    )
    assert listed.status_code == 200
    ids = [car["id"] for car in listed.json()]
    assert sample_car["id"] not in ids
    assert second["id"] in ids


def test_openapi_and_docs_are_available(client: TestClient) -> None:
    openapi = client.get("/openapi.json")
    docs = client.get("/docs")
    redoc = client.get("/redoc")
    assert openapi.status_code == 200
    spec = openapi.json()
    assert spec["openapi"].startswith("3.")
    assert spec["info"]["title"] == "Car Rental System"
    assert spec["servers"][0]["url"] == "http://localhost:8000"
    assert {tag["name"] for tag in spec["tags"]} >= {"cars", "rentals"}
    paths = spec["paths"]
    assert "/cars/" in paths
    assert "/cars/{car_id}" in paths
    assert "/cars/{car_id}/rent" in paths
    assert "/rentals/{rental_id}" in paths
    rent = paths["/cars/{car_id}/rent"]["post"]
    assert "409" in rent["responses"]
    assert "404" in rent["responses"]
    schema_ref = rent["requestBody"]["content"]["application/json"]["schema"]["$ref"]
    assert schema_ref.endswith("RentalCreate")
    cancel = paths["/rentals/{rental_id}"]["delete"]
    assert "204" in cancel["responses"]
    assert "404" in cancel["responses"]
    events = paths["/events"]["get"]["responses"]["200"]["content"]
    assert "text/event-stream" in events
    assert docs.status_code == 200
    assert redoc.status_code == 200


def test_list_available_cars_accepts_timezone_aware_dates(
    client: TestClient, sample_car: dict
) -> None:
    rent = client.post(
        f"/cars/{sample_car['id']}/rent",
        json={
            "user_name": "Ada",
            "start_date": "2026-12-30T10:00:00Z",
            "end_date": "2027-01-02T10:00:00Z",
        },
    )
    assert rent.status_code == 201

    listed = client.get(
        "/cars/",
        params={
            "start_date": "2026-12-31T10:00:00Z",
            "end_date": "2027-01-01T10:00:00Z",
        },
    )
    assert listed.status_code == 200
    assert sample_car["id"] not in [car["id"] for car in listed.json()]

    end_only = client.get(
        "/cars/",
        params={"end_date": "2027-01-05T10:00:00Z"},
    )
    assert end_only.status_code == 200
