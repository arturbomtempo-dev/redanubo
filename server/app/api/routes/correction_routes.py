from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.correction_schema import CorrectionRequest, CorrectionResult
from app.services.correction_service import CorrectionService

router = APIRouter(prefix='/corrections', tags=['corrections'])


@router.post('/essay', response_model=CorrectionResult)
def correct_essay(payload: CorrectionRequest, db: Session = Depends(get_db)):
    service = CorrectionService(db=db)
    return service.correct_essay(payload)
