"""
Error handling middleware for FastAPI
"""
import logging
import traceback
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)

async def exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(
        f"Unhandled exception: {str(exc)}\n"
        f"Path: {request.url.path}\n"
        f"Traceback: {traceback.format_exc()}"
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "error": str(exc) if logger.level == logging.DEBUG else "An unexpected error occurred"
        }
    )

async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """HTTP exception handler"""
    logger.warning(
        f"HTTP exception: {exc.status_code} - {exc.detail}\n"
        f"Path: {request.url.path}"
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Request validation exception handler"""
    logger.warning(
        f"Validation error: {exc.errors()}\n"
        f"Path: {request.url.path}\n"
        f"Body: {exc.body}"
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": exc.errors()
        }
    )

