from __future__ import annotations

import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

_BACKEND_DIR = str(Path(__file__).resolve().parent.parent)
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.alerts import router as alerts_router
from app.api.v1.cyclone_assessment import router as cyclone_assessment_router
from app.api.v1.disasters import router as disasters_router
from app.api.v1.earthquake_assessment import router as earthquake_assessment_router
from app.api.v1.flood_assessment import router as flood_assessment_router
from app.api.v1.health import router as health_router
from app.api.v1.ingestion import router as ingestion_router
from app.api.v1.location import router as location_router
from app.api.v1.notifications import router as notifications_router
from app.api.v1.recommendations import router as recommendations_router
from app.api.v1.routes import router as routes_router
from app.api.v1.safe_locations import router as safe_locations_router
from app.api.v1.hybrid_safe_locations import router as hybrid_safe_locations_router
from app.config import settings
from app.logging_config import configure_logging
from app.middleware import RateLimitMiddleware, SecurityHeadersMiddleware


# Initialize production-ready structured logging
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info(
        "Initializing %s in [%s] mode...",
        settings.app_name,
        settings.environment,
    )

    try:
        yield
    finally:
        logger.info("Application execution completed.")

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.environment != "production" else None,
    redoc_url="/redoc" if settings.environment != "production" else None,
)

@app.get("/")
async def root():
    return {
        "success": True,
        "message": "Disaster Safety API is running",
        "status": "healthy"
    }


@app.get("/health")
async def health():
    return {
        "success": True,
        "status": "healthy"
    }


# 1. Defense-in-depth security headers
app.add_middleware(SecurityHeadersMiddleware)

# 2. Rate limiting middleware
app.add_middleware(
    RateLimitMiddleware,
    per_minute=settings.rate_limit_per_minute,
    enabled=settings.rate_limit_enabled,
)

# 3. Environment-aware CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers
app.include_router(health_router)
app.include_router(location_router)
app.include_router(ingestion_router)
app.include_router(disasters_router)
app.include_router(earthquake_assessment_router)
app.include_router(flood_assessment_router)
app.include_router(cyclone_assessment_router)
app.include_router(safe_locations_router)
app.include_router(hybrid_safe_locations_router)
app.include_router(recommendations_router)
app.include_router(routes_router)
app.include_router(alerts_router)
app.include_router(notifications_router)


@app.exception_handler(RequestValidationError)
async def handle_request_validation_error(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    if request.url.path != "/api/v1/location/validate":
        return await request_validation_exception_handler(request, exc)

    errors = [
        {key: value for key, value in error.items() if key != "input"}
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={"detail": jsonable_encoder(errors)},
    )

