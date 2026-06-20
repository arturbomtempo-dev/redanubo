import base64

import httpx

from app.core.config import settings
from app.exceptions.base import DomainValidationError


class GeminiVisionAdapter:
    """
    Uses Gemini's multimodal API to transcribe text directly from an image.
    Handles handwritten and printed text in Brazilian Portuguese,
    preserving paragraph boundaries without altering the original content.
    """

    api_version = 'v1beta'

    def __init__(self, model_name: str | None = None) -> None:
        resolved_model = model_name or settings.gemini_model
        self.model = resolved_model.removeprefix('models/').strip()
        self.timeout_seconds = settings.gemini_timeout_seconds
        self.api_key = settings.gemini_api_key
        self.last_input_tokens: int | None = None
        self.last_output_tokens: int | None = None

    def is_available(self) -> bool:
        return bool(self.api_key)

    def transcribe(self, image_bytes: bytes, mime_type: str) -> str:
        """
        Send the image inline to Gemini Vision and return the full transcribed text.
        Raises DomainValidationError on API failure or empty response.
        """
        endpoint = (
            f'https://generativelanguage.googleapis.com/'
            f'{self.api_version}/models/{self.model}'
            f':generateContent?key={self.api_key}'
        )
        encoded_image = base64.b64encode(image_bytes).decode('utf-8')
        payload = {
            'contents': [
                {
                    'parts': [
                        {'text': self._build_prompt()},
                        {
                            'inline_data': {
                                'mime_type': mime_type,
                                'data': encoded_image,
                            }
                        },
                    ]
                }
            ]
        }

        with httpx.Client(timeout=self.timeout_seconds) as client:
            try:
                response = client.post(endpoint, json=payload)
                response.raise_for_status()
            except httpx.TimeoutException:
                raise DomainValidationError(
                    'Gemini Vision request timed out. '
                    'Try again or increase GEMINI_TIMEOUT_SECONDS.',
                    status_code=503,
                ) from None
            except httpx.HTTPStatusError as exc:
                raise DomainValidationError(
                    f'Gemini Vision API returned an error: {exc.response.status_code}.',
                    status_code=502,
                ) from exc

        data = response.json()
        usage = data.get('usageMetadata') or {}
        self.last_input_tokens = usage.get('promptTokenCount')
        self.last_output_tokens = usage.get('candidatesTokenCount')

        candidates = data.get('candidates', [])
        if not candidates:
            raise DomainValidationError(
                'Gemini Vision returned no transcription candidates.'
            )

        parts = candidates[0].get('content', {}).get('parts', [])
        if not parts:
            raise DomainValidationError(
                'Gemini Vision returned empty transcription content.'
            )

        return parts[0].get('text', '').strip()

    def _build_prompt(self) -> str:
        return (
            'You are a transcription assistant specialized in '
            'Brazilian Portuguese handwritten essays. '
            'Transcribe ALL text visible in this image exactly '
            'as written by the author. '
            '\n\nRules:\n'
            '1. Preserve every paragraph break — '
            'separate paragraphs with a blank line.\n'
            '2. Do NOT correct spelling, grammar, punctuation, '
            'or content. Transcribe faithfully.\n'
            '3. Do NOT add any commentary, headers, labels, '
            'or markdown formatting.\n'
            '4. Return ONLY the plain transcribed text, nothing else.\n'
            '5. For words that are completely illegible, '
            'write [ilegível] in their place.\n'
            '6. Ignore margin annotations, corrections written in '
            'different ink, or editorial marks — '
            'transcribe only the main body text written by the student.'
        )
