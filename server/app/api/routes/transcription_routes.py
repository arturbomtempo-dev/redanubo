from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.transcription_schema import TranscriptionResult
from app.services.transcription_service import TranscriptionService

router = APIRouter(tags=['transcription'])


@router.post('/transcription', response_model=TranscriptionResult)
def transcribe(
    image: UploadFile = File(
        ..., description='Image file to transcribe (JPEG, PNG, WebP, BMP, TIFF).'
    ),
    db: Session = Depends(get_db),
):
    """
    Transcribe a handwritten or printed image to text.

    Uses Gemini Vision to read the image directly and extract the full essay text with
    paragraphs and spacing preserved. Returns an error if Gemini is unavailable.
    """
    image_bytes = image.file.read()
    content_type = image.content_type or ''
    service = TranscriptionService(db=db)
    return service.transcribe(image_bytes, content_type)
