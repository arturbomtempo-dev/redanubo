from app.exceptions.base import DomainValidationError
from app.models.enums import UserRole, UserStatus


def parse_optional_status(value: str | None) -> UserStatus | None:
    if value is None:
        return None
    try:
        return UserStatus[value.upper()]
    except KeyError as exc:
        valid_statuses = 'ACTIVE, INACTIVE, PENDING_APPROVAL'
        raise DomainValidationError(
            detail='Validation error',
            status_code=400,
            error_type='validation_error',
            title='Validation error',
            errors=[
                {
                    'field': 'status',
                    'message': (
                        f'Invalid status: {value}. Must be one of: {valid_statuses}'
                    ),
                    'code': 'invalid_choice',
                }
            ],
        ) from exc


def parse_optional_role(value: str | None) -> UserRole | None:
    if value is None:
        return None
    try:
        return UserRole[value.upper()]
    except KeyError as exc:
        raise DomainValidationError(
            detail='Validation error',
            status_code=400,
            error_type='validation_error',
            title='Validation error',
            errors=[
                {
                    'field': 'role',
                    'message': (
                        f'Invalid role: {value}. Must be one of: '
                        'STUDENT, TEACHER, STAFF, ALUMNI'
                    ),
                    'code': 'invalid_choice',
                }
            ],
        ) from exc
