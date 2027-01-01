"""Rental listing and cancellation endpoints."""

from fastapi import APIRouter, Depends, Path, Response, status

from app.dependencies import get_rental_service
from app.schemas import ErrorResponse, RentalRead
from app.services.rental_service import RentalService

router = APIRouter(prefix="/rentals", tags=["rentals"])

ERROR_500 = {500: {"model": ErrorResponse, "description": "Internal server error"}}


@router.get(
    "/",
    response_model=list[RentalRead],
    summary="List rentals",
    description="Return every rental that has not been cancelled.",
    responses={200: {"description": "Current rentals"}, **ERROR_500},
)
def list_rentals(
    service: RentalService = Depends(get_rental_service),
) -> list[RentalRead]:
    return service.list_rentals()


@router.delete(
    "/{rental_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Cancel an active rental",
    description="Delete a rental so the car becomes available for those dates again.",
    responses={
        204: {"description": "Rental cancelled"},
        404: {"model": ErrorResponse, "description": "Rental not found"},
        **ERROR_500,
    },
)
def cancel_rental(
    rental_id: int = Path(..., ge=1, description="Rental identifier", examples=[1]),
    service: RentalService = Depends(get_rental_service),
) -> Response:
    service.cancel_rental(rental_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
