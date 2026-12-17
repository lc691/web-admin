"""
Global exception handlers untuk aplikasi FastAPI.
"""

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.utils.logger import log


class BusinessError(Exception):
    """Exception untuk kesalahan proses bisnis."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: dict = None,
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    """Menangani kesalahan validasi request."""

    log.warning(
        "Validation error | path=%s | errors=%s",
        request.url.path,
        exc.errors(),
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "status": "error",
            "message": "Validation error",
            "errors": [
                {
                    "field": ".".join(map(str, error["loc"])),
                    "message": error["msg"],
                    "type": error["type"],
                }
                for error in exc.errors()
            ],
        },
    )


async def business_exception_handler(
    request: Request,
    exc: BusinessError,
):
    """Menangani kesalahan proses bisnis."""

    log.warning(
        "Business error | path=%s | message=%s",
        request.url.path,
        exc.message,
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": "error",
            "message": exc.message,
            "details": exc.details,
        },
    )


async def general_exception_handler(
    request: Request,
    exc: Exception,
):
    """Menangani kesalahan internal aplikasi."""

    log.exception(
        "Unhandled exception | path=%s | error=%s",
        request.url.path,
        exc,
    )

    content = {
        "status": "error",
        "message": (
            str(exc)
            if request.app.debug
            else "Internal server error"
        ),
    }

    if request.app.debug:
        content["type"] = type(exc).__name__

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=content,
    )
