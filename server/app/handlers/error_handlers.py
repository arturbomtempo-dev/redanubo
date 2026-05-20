import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from jose import JWTError
from pydantic import ValidationError

from app.core.config import settings
from app.exceptions.base import DomainValidationError

logger = logging.getLogger(__name__)


def _cors_headers(request: Request) -> dict[str, str]:
    """Return CORS headers if the request origin is in the allowed list."""
    origin = request.headers.get("origin", "")
    if not origin:
        return {}
    allowed = [
        o.strip()
        for o in settings.cors_allowed_origins.split(",")
        if o.strip()
    ]
    if origin in allowed or "*" in allowed:
        return {
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true",
        }
    return {}


def _clean_message(message: str) -> str:
    value_error_prefix = 'Value error, '
    if message.startswith(value_error_prefix):
        return message[len(value_error_prefix) :]
    return message


def _extract_field(location: list) -> str:
    ignored = {'body', 'query', 'path'}
    filtered = [str(item) for item in location if str(item) not in ignored]
    if not filtered:
        return 'field'
    return '.'.join(filtered)


def _format_validation_errors(errors: list[dict]) -> list[dict[str, str]]:
    formatted_errors: list[dict[str, str]] = []
    for error in errors:
        location = error.get('loc', [])
        field = _extract_field(location)
        message = _clean_message(error.get('msg', 'Invalid value'))
        error_type = error.get('type', 'validation_error')
        formatted_errors.append(
            {'field': field, 'message': message, 'code': str(error_type)}
        )
    return formatted_errors


def _validation_error_payload(errors: list[dict[str, str]]) -> dict:
    return {
        'type': 'validation_error',
        'title': 'Validation error',
        'status': 400,
        'detail': 'Validation error',
        'errors': errors,
    }


async def domain_validation_exception_handler(
    request: Request, exc: DomainValidationError
):
    response_payload = {
        'type': exc.error_type,
        'title': exc.title,
        'status': exc.status_code,
        'detail': exc.detail,
    }
    if exc.errors:
        response_payload['errors'] = exc.errors
    return JSONResponse(status_code=exc.status_code, content=response_payload)


async def pydantic_validation_exception_handler(request: Request, exc: ValidationError):
    formatted_errors = _format_validation_errors(exc.errors())
    return JSONResponse(
        status_code=400,
        content=_validation_error_payload(formatted_errors),
    )


async def request_validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    formatted_errors = _format_validation_errors(exc.errors())
    return JSONResponse(
        status_code=400,
        content=_validation_error_payload(formatted_errors),
    )


async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        headers=_cors_headers(request),
        content={
            'type': 'internal_error',
            'title': 'Internal server error',
            'status': 500,
            'detail': 'Internal server error',
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(
        DomainValidationError, domain_validation_exception_handler
    )
    app.add_exception_handler(ValidationError, pydantic_validation_exception_handler)
    app.add_exception_handler(
        RequestValidationError, request_validation_exception_handler
    )
    app.add_exception_handler(JWTError, jwt_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)


async def jwt_exception_handler(request: Request, exc: JWTError):
    return JSONResponse(
        status_code=401,
        content={
            'type': 'authentication_error',
            'title': 'Authentication failed',
            'status': 401,
            'detail': 'Invalid or expired token',
        },
    )
