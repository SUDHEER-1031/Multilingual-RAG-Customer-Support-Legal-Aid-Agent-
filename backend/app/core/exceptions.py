from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Base structured domain exception."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error_code: str = "bad_request",
        details: dict | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}


class ServiceNotConfiguredError(AppError):
    """Raised when an external integration (e.g., OpenAI API key) is missing."""

    def __init__(self, service_name: str, env_var: str) -> None:
        super().__init__(
            message=(
                f"{service_name} is not configured. Set the {env_var} environment "
                "variable and restart the backend service."
            ),
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            error_code="service_not_configured",
            details={"service": service_name, "required_env_var": env_var},
        )


def register_exception_handlers(app: FastAPI) -> None:
    """Register uniform JSON error handlers across the FastAPI app."""

    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.error_code,
                    "message": exc.message,
                    "details": exc.details,
                }
            },
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "validation_error",
                    "message": "Invalid request payload or parameters.",
                    "details": {"errors": exc.errors()},
                }
            },
        )
