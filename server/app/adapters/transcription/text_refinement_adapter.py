import httpx

from app.core.config import settings
from app.exceptions.base import DomainValidationError


class TextRefinementAdapter:
    """
    Uses the Gemini API to correct OCR errors and restore natural text structure.
    Handles accent restoration, broken words, and paragraph reconstruction
    without altering the original content.
    """

    provider_name = 'gemini'
    api_version = 'v1beta'

    def __init__(self) -> None:
        self.model = settings.gemini_model.removeprefix('models/').strip()
        self.timeout_seconds = settings.gemini_timeout_seconds
        self.api_key = settings.gemini_api_key

    def is_available(self) -> bool:
        return bool(self.api_key)

    def refine(self, raw_text: str) -> str:
        """
        Send raw OCR text to Gemini for correction and layout restoration.
        Returns the cleaned text. Raises DomainValidationError on API failure.
        """
        endpoint = (
            f'https://generativelanguage.googleapis.com/'
            f'{self.api_version}/models/{self.model}'
            f':generateContent?key={self.api_key}'
        )
        payload = {'contents': [{'parts': [{'text': self._build_prompt(raw_text)}]}]}

        with httpx.Client(timeout=self.timeout_seconds) as client:
            response = client.post(endpoint, json=payload)
            response.raise_for_status()

        data = response.json()
        candidates = data.get('candidates', [])
        if not candidates:
            raise DomainValidationError(
                'Gemini returned no candidates for text refinement.'
            )

        parts = candidates[0].get('content', {}).get('parts', [])
        if not parts:
            raise DomainValidationError(
                'Gemini returned empty content for text refinement.'
            )

        return parts[0].get('text', '').strip()

    def _build_prompt(self, raw_text: str) -> str:
        return (
            'You are a text reconstruction assistant for a '
            'Brazilian Portuguese essay transcription system. '
            'The following text was extracted by an OCR engine '
            'from a handwritten or scanned image and may '
            'contain errors such as broken words, missing accents, '
            'misread characters, and incorrect line breaks. '
            '\n\n'
            'Your task:\n'
            '1. Correct OCR errors (misread characters, '
            'broken words, missing accents).\n'
            '2. Restore natural paragraph breaks based on '
            'context and textual flow.\n'
            '3. Preserve the original content exactly — '
            'do NOT add, remove, summarize, or interpret anything.\n'
            '4. Do NOT translate. The output must be in the same '
            'language as the input (Brazilian Portuguese).\n'
            '5. Return ONLY the corrected plain text, '
            'with no explanations, headers, or markdown.\n'
            '\n'
            f'OCR output:\n\n{raw_text}'
        )
