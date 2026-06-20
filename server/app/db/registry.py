"""
Ensures all SQLAlchemy models are registered with the mapper before any
database operation is attempted.

SQLAlchemy resolves foreign key references by table name at flush time.
If a model's module has not been imported yet, its table won't be in the
metadata and any FK pointing to it will raise NoReferencedTableError.

Import this module once at application startup (see app/main.py).
"""

from app.models import (
    ai_model_pricing,  # noqa: F401
    ai_token_usage,  # noqa: F401
)
