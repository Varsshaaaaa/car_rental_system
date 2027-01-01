"""Dashboard statistics and live availability event endpoints."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from app.dependencies import get_rental_service
from app.events import event_stream
from app.schemas import ErrorResponse, FleetStats
from app.services.rental_service import RentalService

router = APIRouter(tags=["stats"])

ERROR_500 = {500: {"model": ErrorResponse, "description": "Internal server error"}}


@router.get(
    "/stats/",
    response_model=FleetStats,
    summary="Fleet availability and rental stats",
    description=(
        "Return chart data for availability, utilization, daily rates, "
        "and rental counts."
    ),
    responses={
        200: {"description": "Fleet statistics"},
        400: {"model": ErrorResponse, "description": "Invalid date window"},
        **ERROR_500,
    },
)
def fleet_stats(
    start_date: datetime | None = Query(
        default=None, description="Stats window start. Defaults to now."
    ),
    end_date: datetime | None = Query(
        default=None,
        description=(
            "Stats window end. Defaults to the current moment when both "
            "dates are omitted."
        ),
    ),
    service: RentalService = Depends(get_rental_service),
) -> FleetStats:
    return service.fleet_stats(start_date, end_date)


@router.get(
    "/events",
    summary="Live fleet change stream",
    description="Server-sent events that notify clients when cars or rentals change.",
    response_class=StreamingResponse,
    responses={
        200: {
            "description": "SSE stream of fleet change events",
            "content": {
                "text/event-stream": {
                    "schema": {"type": "string"},
                    "example": (
                        'data: {"type": "fleet_changed", "reason": "car_rented"}\\n\\n'
                    ),
                }
            },
        }
    },
)
async def fleet_events() -> StreamingResponse:
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
