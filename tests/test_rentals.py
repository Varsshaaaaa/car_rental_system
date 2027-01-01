"""Tests for rental booking, overlap rules, cancellation, and fleet-full rejection."""

from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient


def _rent(client: TestClient, car_id: int, start: str, end: str, user: str = "Ada"):
    return client.post(
        f"/cars/{car_id}/rent",
        json={"user_name": user, "start_date": start, "end_date": end},
    )


def test_rent_car_success(client: TestClient, sample_car: dict) -> None:
    response = _rent(
        client, sample_car["id"], "2026-12-30T10:00:00", "2027-01-02T10:00:00"
    )
    assert response.status_code == 201
    data = response.json()
    assert data["car_id"] == sample_car["id"]
    assert data["user_name"] == "Ada"
    assert data["id"] >= 1


def test_rent_missing_car(client: TestClient) -> None:
    response = _rent(client, 42, "2026-12-30T10:00:00", "2027-01-02T10:00:00")
    assert response.status_code == 404


def test_rent_rejects_blank_user_name(client: TestClient, sample_car: dict) -> None:
    response = _rent(
        client,
        sample_car["id"],
        "2026-12-30T10:00:00",
        "2027-01-02T10:00:00",
        user="  ",
    )
    assert response.status_code == 422


def test_rent_rejects_invalid_dates(client: TestClient, sample_car: dict) -> None:
    response = _rent(
        client, sample_car["id"], "2027-01-02T10:00:00", "2026-12-30T10:00:00"
    )
    assert response.status_code == 422


def test_overlapping_rental_is_rejected(client: TestClient, sample_car: dict) -> None:
    # A second car keeps this case distinct from the fleet-full rejection.
    client.post(
        "/cars/",
        json={"make": "Honda", "model": "Civic", "year": 2021, "daily_rate": 40.0},
    )
    first = _rent(
        client, sample_car["id"], "2026-12-30T10:00:00", "2027-01-02T10:00:00"
    )
    assert first.status_code == 201

    overlap = _rent(
        client,
        sample_car["id"],
        "2027-01-01T10:00:00",
        "2027-01-03T10:00:00",
        user="Grace",
    )
    assert overlap.status_code == 409
    assert "overlapping" in overlap.json()["detail"].lower()


def test_adjacent_rentals_are_allowed(client: TestClient, sample_car: dict) -> None:
    first = _rent(
        client, sample_car["id"], "2026-12-30T10:00:00", "2027-01-02T10:00:00"
    )
    assert first.status_code == 201

    # End time is exclusive, so a booking that starts at 10:00 is allowed.
    adjacent = _rent(
        client,
        sample_car["id"],
        "2027-01-02T10:00:00",
        "2027-01-04T10:00:00",
        user="Grace",
    )
    assert adjacent.status_code == 201


def test_cancel_rental_frees_car(client: TestClient, sample_car: dict) -> None:
    rental = _rent(
        client, sample_car["id"], "2026-12-30T10:00:00", "2027-01-02T10:00:00"
    ).json()

    cancel = client.delete(f"/rentals/{rental['id']}")
    assert cancel.status_code == 204

    listed = client.get(
        "/cars/",
        params={
            "start_date": "2026-12-30T10:00:00",
            "end_date": "2027-01-02T10:00:00",
        },
    )
    ids = [car["id"] for car in listed.json()]
    assert sample_car["id"] in ids

    rerent = _rent(
        client, sample_car["id"], "2026-12-30T10:00:00", "2027-01-02T10:00:00"
    )
    assert rerent.status_code == 201


def test_cancel_missing_rental(client: TestClient) -> None:
    response = client.delete("/rentals/999")
    assert response.status_code == 404


def test_all_cars_rented_rejects_new_request(client: TestClient) -> None:
    car_a = client.post(
        "/cars/",
        json={"make": "Toyota", "model": "Camry", "year": 2022, "daily_rate": 45.0},
    ).json()
    car_b = client.post(
        "/cars/",
        json={"make": "Honda", "model": "Civic", "year": 2021, "daily_rate": 40.0},
    ).json()

    first = _rent(client, car_a["id"], "2026-12-30T10:00:00", "2027-01-02T10:00:00")
    second = _rent(client, car_b["id"], "2026-12-30T10:00:00", "2027-01-02T10:00:00")
    assert first.status_code == 201
    assert second.status_code == 201

    listed = client.get(
        "/cars/",
        params={
            "start_date": "2026-12-30T10:00:00",
            "end_date": "2027-01-02T10:00:00",
        },
    )
    assert listed.status_code == 200
    assert listed.json() == []

    blocked = _rent(
        client, car_a["id"], "2026-12-31T10:00:00", "2027-01-01T10:00:00", user="Linus"
    )
    assert blocked.status_code == 409
    assert "all cars are rented" in blocked.json()["detail"].lower()


def test_list_rentals(client: TestClient, sample_car: dict) -> None:
    _rent(client, sample_car["id"], "2026-12-30T10:00:00", "2027-01-02T10:00:00")
    response = client.get("/rentals/")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_rent_accepts_timezone_aware_dates_and_detects_overlap(
    client: TestClient, sample_car: dict
) -> None:
    client.post(
        "/cars/",
        json={"make": "Honda", "model": "Civic", "year": 2021, "daily_rate": 40.0},
    )
    first = _rent(
        client,
        sample_car["id"],
        "2026-12-30T10:00:00Z",
        "2027-01-02T10:00:00Z",
    )
    assert first.status_code == 201

    overlap = _rent(
        client,
        sample_car["id"],
        "2026-12-31T15:30:00+05:30",
        "2027-01-03T15:30:00+05:30",
        user="Grace",
    )
    assert overlap.status_code == 409
    assert "overlapping" in overlap.json()["detail"].lower()


def test_concurrent_rentals_prevent_double_booking(
    client: TestClient, sample_car: dict
) -> None:
    def book(idx: int) -> int:
        resp = _rent(
            client,
            sample_car["id"],
            "2027-03-01T10:00:00",
            "2027-03-05T10:00:00",
            user=f"User {idx}",
        )
        return resp.status_code

    with ThreadPoolExecutor(max_workers=4) as pool:
        statuses = list(pool.map(book, range(4)))

    assert statuses.count(201) == 1
    assert statuses.count(409) == 3
