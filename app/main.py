"""FastAPI application setup, CORS, health check, and error handling."""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.events import set_event_loop
from app.routers import cars_router, rentals_router, stats_router
from app.schemas import ErrorResponse, HealthResponse

OPENAPI_TAGS = [
    {"name": "cars", "description": "Fleet inventory and rental booking."},
    {"name": "rentals", "description": "Active rentals and cancellations."},
    {
        "name": "stats",
        "description": "Dashboard statistics and live availability events.",
    },
    {"name": "health", "description": "Service health."},
]

@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Store the running loop so rental changes can publish SSE events."""
    set_event_loop(asyncio.get_running_loop())
    yield


app = FastAPI(
    title="Car Rental System",
    description=(
        "Rent cars with date-range availability checks. "
        "Overlapping rentals for the same car are rejected, "
        "and cancellations free the dates."
    ),
    version="1.0.0",
    servers=[{"url": "http://localhost:8000", "description": "Local development"}],
    openapi_tags=OPENAPI_TAGS,
    contact={"name": "Car Rental System"},
    license_info={"name": "MIT"},
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cars_router)
app.include_router(rentals_router)
app.include_router(stats_router)


@app.get(
    "/health",
    tags=["health"],
    summary="Health check",
    response_model=HealthResponse,
    responses={200: {"description": "Service is healthy"}},
)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.exception_handler(Exception)
async def unhandled_exception_handler(
    _request: Request, exc: Exception
) -> JSONResponse:
    """Return JSON for HTTP errors and hide unexpected internals behind a 500."""
    if isinstance(exc, StarletteHTTPException):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(detail="Internal server error").model_dump(),
    )
