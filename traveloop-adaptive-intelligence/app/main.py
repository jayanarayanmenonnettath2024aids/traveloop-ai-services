"""
Traveloop Adaptive Intelligence Engine
app/main.py

FastAPI application entry point.
Registers all routers, middleware, and lifecycle events.

Integration Note:
    To merge this into the main Traveloop backend:
    1. Copy the entire 'app/' directory
    2. In the main app's FastAPI instance, include these routers:
       app.include_router(intelligence_router, prefix="/api/v1")
       app.include_router(personality_router, prefix="/api/v1")
       app.include_router(summary_router, prefix="/api/v1")
    3. Copy .env variables (see .env.example)
    4. Install requirements.txt dependencies
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager

from app.config.settings import settings
from app.constants.constants import API_V1_PREFIX, TAG_HEALTH
from app.middleware.error_handler import ErrorHandlerMiddleware, validation_exception_handler
from app.routes.intelligence_routes import router as intelligence_router
from app.routes.personality_routes import router as personality_router
from app.routes.summary_routes import router as summary_router
from app.models.response_models import HealthResponse
from app.utils.logger import get_logger
from app.utils.helpers import utcnow_iso

logger = get_logger(__name__)


# ── Lifecycle Events ──────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(
        "Traveloop AI Engine starting up",
        extra={
            "version": settings.app_version,
            "ai_provider": settings.ai_provider,
            "env": settings.app_env,
        },
    )
    yield
    logger.info("Traveloop AI Engine shutting down")


# ── FastAPI App Instance ──────────────────────────────────────
app = FastAPI(
    title=settings.app_title,
    version=settings.app_version,
    description=settings.app_description,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    contact={
        "name": "Traveloop AI Team",
        "url": "https://traveloop.ai",
    },
    license_info={
        "name": "MIT",
    },
)

# ── Middleware ─────────────────────────────────────────────────
# Order matters: ErrorHandlerMiddleware wraps everything
app.add_middleware(ErrorHandlerMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Exception Handlers ────────────────────────────────────────
app.add_exception_handler(RequestValidationError, validation_exception_handler)

# ── Routers ───────────────────────────────────────────────────
app.include_router(intelligence_router, prefix=API_V1_PREFIX)
app.include_router(personality_router, prefix=API_V1_PREFIX)
app.include_router(summary_router, prefix=API_V1_PREFIX)


# ── Health Check ──────────────────────────────────────────────
@app.get(
    "/health",
    tags=[TAG_HEALTH],
    response_model=HealthResponse,
    summary="Health Check",
    description="Returns the current health status of the AI engine service.",
)
async def health_check() -> HealthResponse:
    """Simple health check for container orchestration and monitoring."""
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        ai_provider=settings.ai_provider,
        timestamp=utcnow_iso(),
    )


# ── Root Redirect ─────────────────────────────────────────────
@app.get("/", include_in_schema=False)
async def root():
    return {
        "service": settings.app_title,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
        "api_prefix": API_V1_PREFIX,
    }
