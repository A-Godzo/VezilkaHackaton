from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppError(Exception):
    status_code = 400
    code = "app_error"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


def _mk(name: str, status: int, code: str):
    return type(name, (AppError,), {"status_code": status, "code": code})


Unauthorized = _mk("Unauthorized", 401, "unauthorized")
NotFound = _mk("NotFound", 404, "not_found")
Conflict = _mk("Conflict", 409, "conflict")
ValidationFailed = _mk("ValidationFailed", 422, "validation_failed")
ProcessingError = _mk("ProcessingError", 422, "processing_failed")
TooManyRequests = _mk("TooManyRequests", 429, "rate_limited")
UpstreamError = _mk("UpstreamError", 502, "upstream_error")
ServiceUnavailable = _mk("ServiceUnavailable", 503, "unavailable")


def register_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _handle(_: Request, exc: AppError):
        return JSONResponse(status_code=exc.status_code,
                            content={"error": {"code": exc.code, "message": exc.message}})

    @app.exception_handler(Exception)
    async def _unhandled(_: Request, exc: Exception):  # never leak stack traces
        import logging
        logging.getLogger("app").exception("Unhandled error", exc_info=exc)
        return JSONResponse(status_code=500, content={"error": {"code": "internal", "message": "Something went wrong on our side."}})
