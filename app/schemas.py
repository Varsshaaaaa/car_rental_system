"""Pydantic request and response models used by the OpenAPI schema."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class CarCreate(BaseModel):
    """Payload for adding a car to the fleet."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "make": "Toyota",
                "model": "Camry",
                "year": 2022,
                "daily_rate": 45.0,
            }
        }
    )

    make: str = Field(
        ..., min_length=1, description="Car manufacturer", examples=["Toyota"]
    )
    model: str = Field(
        ..., min_length=1, description="Car model name", examples=["Camry"]
    )
    year: int = Field(..., ge=1886, le=2100, description="Model year", examples=[2022])
    daily_rate: float = Field(
        ...,
        gt=0,
        description="Rental price per day; must be greater than 0",
        examples=[45.0],
    )

    @field_validator("make", "model")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be blank")
        return cleaned


class CarRead(BaseModel):
    """Car details returned by the API."""

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "make": "Toyota",
                "model": "Camry",
                "year": 2022,
                "daily_rate": 45.0,
                "available": True,
            }
        },
    )

    id: int = Field(..., description="Car identifier")
    make: str
    model: str
    year: int
    daily_rate: float
    available: bool = Field(
        ..., description="True when the car is free at the current time"
    )


class RentalCreate(BaseModel):
    """Payload for renting a car over [start_date, end_date)."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "user_name": "Ada Lovelace",
                "start_date": "2026-12-30T10:00:00",
                "end_date": "2027-01-02T10:00:00",
            }
        }
    )

    user_name: str = Field(
        ...,
        min_length=1,
        description="Name of the renter",
        examples=["Ada Lovelace"],
    )
    start_date: datetime = Field(
        ...,
        description="Rental start; inclusive",
        examples=["2026-12-30T10:00:00"],
    )
    end_date: datetime = Field(
        ...,
        description="Rental end; exclusive",
        examples=["2027-01-02T10:00:00"],
    )

    @field_validator("user_name")
    @classmethod
    def strip_user_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be blank")
        return cleaned

    @field_validator("start_date", "end_date", mode="after")
    @classmethod
    def normalize_tz(cls, value: datetime) -> datetime:
        """Convert timezone-aware timestamps to naive local time for SQLite."""
        if value.tzinfo is not None:
            return value.astimezone().replace(tzinfo=None)
        return value

    @model_validator(mode="after")
    def validate_date_range(self) -> "RentalCreate":
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class RentalRead(BaseModel):
    """Rental details returned after a successful booking."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="Rental identifier")
    car_id: int
    user_name: str
    start_date: datetime
    end_date: datetime
    rental_date: datetime = Field(..., description="Time the rental was created")


class ErrorResponse(BaseModel):
    """Standard error body for business-rule and missing-resource failures."""

    detail: str = Field(
        ...,
        description="Human-readable error message",
        examples=["Car 1 not found"],
    )


class HealthResponse(BaseModel):
    """Health-check payload."""

    status: str = Field(..., examples=["ok"])


class CarStat(BaseModel):
    """Per-car chart row for the dashboard."""

    id: int
    label: str
    daily_rate: float
    available_for_period: bool
    rental_count: int


class FleetStats(BaseModel):
    """Aggregate fleet statistics for a date window."""

    total_cars: int
    available_cars: int
    rented_cars: int
    active_rentals: int
    utilization_percent: float
    cars: list[CarStat]
