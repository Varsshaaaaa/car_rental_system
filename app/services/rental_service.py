"""Availability, booking, cancellation, and dashboard statistics."""

from datetime import datetime, timedelta
import threading

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.events import publish
from app.models import Car, Rental
from app.schemas import CarCreate, CarRead, CarStat, FleetStats, RentalCreate

DEFAULT_WINDOW = timedelta(days=1)
CURRENT_MOMENT = timedelta(seconds=1)
_booking_lock = threading.Lock()


def utc_now() -> datetime:
    """Return a naive local timestamp matching the UI datetime-local values."""
    return datetime.now().replace(microsecond=0)


def normalize_datetime(value: datetime) -> datetime:
    """Normalize timezone-aware timestamps to naive local time for comparisons."""
    if value.tzinfo is not None:
        return value.astimezone().replace(tzinfo=None)
    return value


def default_availability_window(
    start_date: datetime | None, end_date: datetime | None
) -> tuple[datetime, datetime]:
    """Resolve the availability window used by list and stats endpoints."""
    # GET /cars/ with no dates means "available right now".
    if start_date is None and end_date is None:
        start = utc_now()
        return start, start + CURRENT_MOMENT

    start = normalize_datetime(start_date) if start_date is not None else utc_now()
    end = (
        normalize_datetime(end_date)
        if end_date is not None
        else (start + DEFAULT_WINDOW)
    )
    if end <= start:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="end_date must be after start_date",
        )
    return start, end


def ranges_overlap(
    start_a: datetime, end_a: datetime, start_b: datetime, end_b: datetime
) -> bool:
    """Half-open intervals: [start, end). Adjacent bookings do not overlap."""
    start_a = normalize_datetime(start_a)
    end_a = normalize_datetime(end_a)
    start_b = normalize_datetime(start_b)
    end_b = normalize_datetime(end_b)
    return start_a < end_b and start_b < end_a


class RentalService:
    """Database operations for cars and rentals, injected with a session."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_car(self, payload: CarCreate) -> Car:
        """Insert a car and notify live clients."""
        car = Car(
            make=payload.make,
            model=payload.model,
            year=payload.year,
            daily_rate=payload.daily_rate,
            available=True,
        )
        self.db.add(car)
        self.db.commit()
        self.db.refresh(car)
        publish("fleet_changed", reason="car_added", car_id=car.id)
        return car

    def get_car(self, car_id: int) -> CarRead:
        """Return one car with live current-moment availability (read-only)."""
        car = self.db.get(Car, car_id)
        if car is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Car {car_id} not found",
            )
        now = utc_now()
        free_now = self.is_car_free_for_period(car.id, now, now + CURRENT_MOMENT)
        return CarRead(
            id=car.id,
            make=car.make,
            model=car.model,
            year=car.year,
            daily_rate=car.daily_rate,
            available=free_now,
        )

    def list_available_cars(
        self, start_date: datetime | None = None, end_date: datetime | None = None
    ) -> list[CarRead]:
        """Return cars with no overlapping rental in the requested window (read-only)."""
        start, end = default_availability_window(start_date, end_date)
        now = utc_now()
        cars = self.db.query(Car).order_by(Car.id).all()
        available_cars: list[CarRead] = []
        for car in cars:
            if self.is_car_free_for_period(car.id, start, end):
                free_now = self.is_car_free_for_period(
                    car.id, now, now + CURRENT_MOMENT
                )
                available_cars.append(
                    CarRead(
                        id=car.id,
                        make=car.make,
                        model=car.model,
                        year=car.year,
                        daily_rate=car.daily_rate,
                        available=free_now,
                    )
                )
        return available_cars

    def list_rentals(self) -> list[Rental]:
        """Return active rentals, newest first."""
        return self.db.query(Rental).order_by(Rental.id.desc()).all()

    def rent_car(self, car_id: int, payload: RentalCreate) -> Rental:
        """Book a car when it is free for the requested dates."""
        start = normalize_datetime(payload.start_date)
        end = normalize_datetime(payload.end_date)

        with _booking_lock:
            car = self.db.get(Car, car_id)
            if car is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Car {car_id} not found",
                )

            if not self.is_car_free_for_period(car_id, start, end):
                # Check this car first so overlap stays a car-specific 409.
                # Report fleet-full only when no car is free for the window.
                if not self.any_car_free_for_period(start, end):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="All cars are rented for the requested period",
                    )
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Car {car_id} is already booked for overlapping dates",
                )

            rental = Rental(
                car_id=car_id,
                user_name=payload.user_name,
                start_date=start,
                end_date=end,
            )
            self.db.add(rental)
            self.db.flush()
            self._refresh_car_availability(car)
            self.db.commit()
            self.db.refresh(rental)

        publish(
            "fleet_changed",
            reason="car_rented",
            car_id=car_id,
            rental_id=rental.id,
        )
        return rental

    def cancel_rental(self, rental_id: int) -> None:
        """Delete a rental so those dates become bookable again."""
        rental = self.db.get(Rental, rental_id)
        if rental is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Rental {rental_id} not found",
            )
        car = self.db.get(Car, rental.car_id)
        self.db.delete(rental)
        self.db.flush()
        if car is not None:
            self._refresh_car_availability(car)
        self.db.commit()
        publish("fleet_changed", reason="rental_cancelled", rental_id=rental_id)

    def is_car_free_for_period(
        self, car_id: int, start_date: datetime, end_date: datetime
    ) -> bool:
        """True when the car has no overlapping rental in [start, end)."""
        rentals = self.db.query(Rental).filter(Rental.car_id == car_id).all()
        return not any(
            ranges_overlap(start_date, end_date, rental.start_date, rental.end_date)
            for rental in rentals
        )

    def any_car_free_for_period(self, start_date: datetime, end_date: datetime) -> bool:
        """True when at least one car is free for the requested window."""
        cars = self.db.query(Car).all()
        if not cars:
            return False
        return any(
            self.is_car_free_for_period(car.id, start_date, end_date) for car in cars
        )

    def fleet_stats(
        self, start_date: datetime | None = None, end_date: datetime | None = None
    ) -> FleetStats:
        """Build chart data for availability, rates, and rental counts (read-only)."""
        start, end = default_availability_window(start_date, end_date)
        now = utc_now()
        cars = self.db.query(Car).order_by(Car.id).all()
        rentals = self.db.query(Rental).all()
        active_rentals = [
            rental for rental in rentals if normalize_datetime(rental.end_date) > now
        ]
        rental_counts: dict[int, int] = {}
        for rental in active_rentals:
            rental_counts[rental.car_id] = rental_counts.get(rental.car_id, 0) + 1

        car_stats: list[CarStat] = []
        available_count = 0
        for car in cars:
            free = self.is_car_free_for_period(car.id, start, end)
            if free:
                available_count += 1
            car_stats.append(
                CarStat(
                    id=car.id,
                    label=f"{car.make} {car.model}",
                    daily_rate=car.daily_rate,
                    available_for_period=free,
                    rental_count=rental_counts.get(car.id, 0),
                )
            )

        total = len(cars)
        rented = total - available_count
        utilization = round((rented / total) * 100, 1) if total else 0.0
        return FleetStats(
            total_cars=total,
            available_cars=available_count,
            rented_cars=rented,
            active_rentals=len(active_rentals),
            utilization_percent=utilization,
            cars=car_stats,
        )

    def _refresh_car_availability(self, car: Car) -> None:
        """Set cars.available from whether the car is free at the current time."""
        now = utc_now()
        car.available = self.is_car_free_for_period(
            car.id, now, now + timedelta(seconds=1)
        )
