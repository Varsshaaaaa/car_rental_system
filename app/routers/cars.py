"""Car inventory and rental booking endpoints."""

from datetime import datetime

from fastapi import APIRouter, Depends, Path, Query, status

from app.dependencies import get_rental_service
from app.schemas import CarCreate, CarRead, ErrorResponse, RentalCreate, RentalRead
from app.services.rental_service import RentalService

router = APIRouter(prefix="/cars", tags=["cars"])

ERROR_500 = {500: {"model": ErrorResponse, "description": "Internal server error"}}


@router.post(
    "/",
    response_model=CarRead,
    status_code=status.HTTP_201_CREATED,
    summary="Add a new car",
    description="Create a car in the fleet. `daily_rate` must be greater than 0.",
    responses={
        201: {"description": "Car created"},
        **ERROR_500,
    },
)
def add_car(
    payload: CarCreate, service: RentalService = Depends(get_rental_service)
) -> CarRead:
    return service.create_car(payload)


@router.get(
    "/",
    response_model=list[CarRead],
    summary="Retrieve all available cars",
    description=(
        "Return cars that have no overlapping rental in the requested window. "
        "If both dates are omitted, availability is checked for the current moment."
    ),
    responses={
        200: {"description": "Available cars"},
        400: {"model": ErrorResponse, "description": "Invalid date window"},
        **ERROR_500,
    },
)
def list_available_cars(
    start_date: datetime | None = Query(
        default=None,
        description="Availability window start. Defaults to now.",
        examples=["2026-12-30T10:00:00"],
    ),
    end_date: datetime | None = Query(
        default=None,
        description=(
            "Availability window end. If both dates are omitted, "
            "availability is checked for the current moment."
        ),
        examples=["2027-01-02T10:00:00"],
    ),
    service: RentalService = Depends(get_rental_service),
) -> list[CarRead]:
    return service.list_available_cars(start_date, end_date)


@router.get(
    "/{car_id}",
    response_model=CarRead,
    summary="Retrieve car details",
    description=(
        "Return one car by ID, including whether it is free at the current time."
    ),
    responses={
        200: {"description": "Car details"},
        404: {"model": ErrorResponse, "description": "Car not found"},
        **ERROR_500,
    },
)
def get_car(
    car_id: int = Path(..., ge=1, description="Car identifier", examples=[1]),
    service: RentalService = Depends(get_rental_service),
) -> CarRead:
    return service.get_car(car_id)


@router.post(
    "/{car_id}/rent",
    response_model=RentalRead,
    status_code=status.HTTP_201_CREATED,
    summary="Rent a car for a period",
    description=(
        "Rent a car for `[start_date, end_date)`. "
        "The request is rejected if the car is already booked for overlapping dates, "
        "or if every car is rented for that period."
    ),
    responses={
        201: {"description": "Rental created"},
        404: {"model": ErrorResponse, "description": "Car not found"},
        409: {
            "model": ErrorResponse,
            "description": "Car unavailable for the dates, or all cars are rented",
        },
        **ERROR_500,
    },
)
def rent_car(
    payload: RentalCreate,
    car_id: int = Path(..., ge=1, description="Car identifier", examples=[1]),
    service: RentalService = Depends(get_rental_service),
) -> RentalRead:
    return service.rent_car(car_id, payload)
