from typing import Protocol

from app.schemas.correction_schema import CorrectionRequest, CorrectionResult


class CorrectionProvider(Protocol):
    def correct_text(self, payload: CorrectionRequest) -> CorrectionResult: ...
