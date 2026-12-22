import logging

from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


class AppError(APIException):
    """Raise this in services for business errors, e.g. 403 EMAIL_NOT_VERIFIED, 409 conflicts."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Request failed."
    default_code = "ERROR"

    def __init__(self, detail=None, code=None, status_code=None):
        super().__init__(detail, code)
        if status_code is not None:
            self.status_code = status_code


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    # Not a DRF error (a bug) → log it, return a safe 500 without details
    if response is None:
        logger.exception("Unhandled error", exc_info=exc)
        return Response(
            {"detail": "Internal server error.", "code": "INTERNAL_ERROR"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    # Form/field errors → keep the per-field messages under "errors"
    if isinstance(exc, ValidationError):
        response.data = {
            "detail": "Validation failed.",
            "code": "VALIDATION_ERROR",
            "errors": response.data,
        }
        return response

    # Everything else (401, 403, 404, 405, 409, AppError...)
    code = exc.get_codes() if hasattr(exc, "get_codes") else "error"
    response.data = {
        "detail": str(exc.detail) if hasattr(exc, "detail") else str(exc),
        "code": str(code).upper(),
    }
    return response