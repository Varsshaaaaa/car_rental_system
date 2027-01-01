"""Tests for dashboard statistics after a rental is created."""

from fastapi.testclient import TestClient


def test_fleet_stats_reflect_rentals(client: TestClient, sample_car: dict) -> None:
    client.post(
        "/cars/",
        json={"make": "Honda", "model": "Civic", "year": 2021, "daily_rate": 40.0},
    )
    client.post(
        f"/cars/{sample_car['id']}/rent",
        json={
            "user_name": "Ada",
            "start_date": "2026-12-30T10:00:00",
            "end_date": "2027-01-02T10:00:00",
        },
    )

    response = client.get(
        "/stats/",
        params={
            "start_date": "2026-12-31T10:00:00",
            "end_date": "2027-01-01T10:00:00",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_cars"] == 2
    assert data["available_cars"] == 1
    assert data["rented_cars"] == 1
    assert data["active_rentals"] == 1
    assert data["utilization_percent"] == 50.0
    rented = next(car for car in data["cars"] if car["id"] == sample_car["id"])
    assert rented["available_for_period"] is False
    assert rented["rental_count"] == 1


def test_fleet_stats_excludes_past_rentals_and_handles_tz_dates(
    client: TestClient, sample_car: dict
) -> None:
    client.post(
        f"/cars/{sample_car['id']}/rent",
        json={
            "user_name": "Past User",
            "start_date": "2020-01-01T10:00:00",
            "end_date": "2020-01-02T10:00:00",
        },
    )
    response = client.get(
        "/stats/",
        params={
            "start_date": "2026-12-31T10:00:00Z",
            "end_date": "2027-01-01T10:00:00Z",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["active_rentals"] == 0
    assert data["cars"][0]["rental_count"] == 0
