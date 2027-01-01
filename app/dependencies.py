"""FastAPI dependencies that inject database sessions into route handlers."""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.rental_service import RentalService


def get_rental_service(db: Session = Depends(get_db)) -> RentalService:
    """Provide a request-scoped rental service backed by an injected DB session."""
    return RentalService(db)
