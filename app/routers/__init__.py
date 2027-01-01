"""API routers exported for the FastAPI application."""

from app.routers.cars import router as cars_router
from app.routers.rentals import router as rentals_router
from app.routers.stats import router as stats_router

__all__ = ["cars_router", "rentals_router", "stats_router"]
