"""
Traveloop Adaptive Intelligence Engine
middleware/error_handler.py

Centralized error handling middleware.
Intercepts unhandled exceptions and returns structured API error responses.
"""

import time
import traceback
from uuid import uuid4

from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.middleware.base import BaseHTTPMiddleware

from app.utils.logger import get_logger
from app.utils.helpers import utcnow_iso

logger = get_logger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """
    Global error handler middleware.

    Catches all unhandled exceptions and returns structured JSON error responses.
    Also logs request timing for every API call.
    """

    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid4())
        start_time = time.perf_counter()

        # Attach request_id to request state for downstream use
        request.state.request_id = request_id

        try:
            response = await call_next(request)
            elapsed_ms = (time.perf_counter() - start_time) * 1000

            logger.info(
                "Request completed",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "elapsed_ms": round(elapsed_ms, 2),
                    "request_id": request_id,
                },
            )
            return response

        except Exception as exc:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            logger.error(
                "Unhandled exception",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "error": str(exc),
                    "elapsed_ms": round(elapsed_ms, 2),
                    "request_id": request_id,
                },
            )
            logger.debug(traceback.format_exc())

            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": "INTERNAL_SERVER_ERROR",
                    "message": "An unexpected error occurred. Please try again later.",
                    "request_id": request_id,
                    "timestamp": utcnow_iso(),
                },
            )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle Pydantic validation errors with a clean, structured response.
    Registered directly on the FastAPI app in main.py.
    """
    request_id = getattr(request.state, "request_id", str(uuid4()))
    errors = exc.errors()

    logger.warning(
        "Request validation failed",
        extra={
            "path": request.url.path,
            "errors": errors,
            "request_id": request_id,
        },
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "VALIDATION_ERROR",
            "message": "Request validation failed. Check the 'details' field for specific errors.",
            "details": errors,
            "request_id": request_id,
            "timestamp": utcnow_iso(),
        },
    )
