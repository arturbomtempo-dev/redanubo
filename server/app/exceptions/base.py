from fastapi import status


class DomainValidationError(Exception):
    def __init__(
        self,
        detail: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error_type: str = 'domain_error',
        title: str = 'Domain validation error',
        errors: list[dict[str, str]] | None = None,
    ):
        self.detail = detail
        self.status_code = status_code
        self.error_type = error_type
        self.title = title
        self.errors = errors or []
        super().__init__(detail)


class ConflictError(DomainValidationError):
    def __init__(self, detail: str):
        super().__init__(
            detail,
            status_code=status.HTTP_409_CONFLICT,
            error_type='conflict_error',
            title='Conflict',
        )


class NotFoundError(DomainValidationError):
    def __init__(self, detail: str):
        super().__init__(
            detail,
            status_code=status.HTTP_404_NOT_FOUND,
            error_type='not_found_error',
            title='Resource not found',
        )


class UnauthorizedError(DomainValidationError):
    def __init__(self, detail: str = 'Invalid credentials'):
        super().__init__(
            detail,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_type='authentication_error',
            title='Authentication failed',
        )
