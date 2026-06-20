import logging

from fastapi import status
from sqlalchemy.orm import Session

from app.adapters.mock.fallback_data import MOCK_TRANSCRIPTION
from app.adapters.transcription.gemini_vision_adapter import GeminiVisionAdapter
from app.core.config import settings
from app.exceptions.base import DomainValidationError
from app.schemas.transcription_schema import TranscriptionResult
from app.services.model_config_service import ModelConfigService

logger = logging.getLogger(__name__)

_ALLOWED_MIME_TYPES = frozenset(
    {
        'image/jpeg',
        'image/png',
        'image/webp',
        'image/bmp',
        'image/tiff',
    }
)
_MAX_IMAGE_SIZE_BYTES = 10 * 1024 * 1024


class TranscriptionService:
    """
    Orchestrates image-to-text transcription using Gemini Vision.
    If Gemini is unavailable or fails, returns a clear error to the client.
    """

    def __init__(self, db: Session | None = None) -> None:
        self.db = db
        model_name = (
            ModelConfigService(db).get_runtime_model_name() if db else None
        )
        self._vision = GeminiVisionAdapter(model_name=model_name)
        logger.info(
            'Transcription service initialized with model=%s', self._vision.model
        )

    def transcribe(self, image_bytes: bytes, content_type: str) -> TranscriptionResult:
        """
        Transcribe an image to text using Gemini Vision.

        When ``USE_MOCK_FALLBACK`` is enabled and the API call fails (quota
        exceeded, invalid key, timeout, 502, etc.), the service transparently
        returns a pre-defined mock transcription so the full user flow can be
        tested without consuming API tokens.
        """
        self._validate_upload(image_bytes, content_type)

        if not self._vision.is_available():
            if settings.use_mock_fallback:
                logger.warning(
                    'Gemini API key not configured — returning mock transcription '
                    '(USE_MOCK_FALLBACK=true).'
                )
                return TranscriptionResult(
                    transcribed_text=MOCK_TRANSCRIPTION,
                    status='success',
                    provider='mock_fallback',
                )
            raise DomainValidationError(
                'Transcription service unavailable: GEMINI_API_KEY is not configured.',
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        try:
            transcribed_text = self._vision.transcribe(image_bytes, content_type)
        except Exception as exc:
            if settings.use_mock_fallback:
                logger.warning(
                    'Gemini Vision API failed (%s) — returning mock transcription '
                    '(USE_MOCK_FALLBACK=true).',
                    exc,
                )
                return TranscriptionResult(
                    transcribed_text=MOCK_TRANSCRIPTION,
                    status='success',
                    provider='mock_fallback',
                )
            raise

        if not transcribed_text.strip():
            raise DomainValidationError(
                'No text could be extracted from the image. '
                'Ensure the image contains readable handwritten or printed text.',
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            )

        return TranscriptionResult(
            transcribed_text=transcribed_text,
            status='success',
            provider='gemini_vision',
        )

    def _validate_upload(self, image_bytes: bytes, content_type: str) -> None:
        if len(image_bytes) > _MAX_IMAGE_SIZE_BYTES:
            raise DomainValidationError(
                f'Image exceeds the maximum allowed size of '
                f'{_MAX_IMAGE_SIZE_BYTES // (1024 * 1024)} MB.',
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            )
        if content_type not in _ALLOWED_MIME_TYPES:
            raise DomainValidationError(
                f'Unsupported file type "{content_type}". '
                f'Accepted types: {", ".join(sorted(_ALLOWED_MIME_TYPES))}.',
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            )
