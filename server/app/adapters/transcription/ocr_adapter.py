from __future__ import annotations

import numpy as np

_MIN_CONFIDENCE = 0.3
_READER = None


def _get_reader():
    """Return the shared EasyOCR reader; initializes on first call (lazy singleton)."""
    global _READER
    if _READER is None:
        import easyocr

        _READER = easyocr.Reader(['pt', 'en'], gpu=False, verbose=False)
    return _READER


class OCRAdapter:
    """
    Wraps EasyOCR to extract structured text from a preprocessed image.
    Uses a module-level lazy singleton so the model loads only once per process.
    Reconstructs paragraph structure based on vertical position and line spacing.
    """

    def extract_text(self, image: np.ndarray) -> str:
        """Run OCR on the image; returns extracted text with paragraphs preserved."""
        reader = _get_reader()
        detections = reader.readtext(image, detail=1, paragraph=False)
        return self._assemble_paragraphs(detections)

    def _assemble_paragraphs(self, detections: list) -> str:
        """
        Reconstruct paragraphs from EasyOCR detections.
        Each detection is (bounding_box, text, confidence).
        Lines are sorted by vertical center, then grouped into paragraphs
        when the vertical gap between consecutive lines exceeds
        1.5× the average line height.
        """
        lines: list[tuple[float, float, str]] = []

        for bounding_box, text, confidence in detections:
            if confidence < _MIN_CONFIDENCE or not text.strip():
                continue
            y_coords = [point[1] for point in bounding_box]
            y_center = sum(y_coords) / len(y_coords)
            line_height = max(y_coords) - min(y_coords)
            lines.append((y_center, line_height, text.strip()))

        lines.sort(key=lambda item: item[0])

        if not lines:
            return ''

        avg_line_height = sum(h for _, h, _ in lines) / len(lines)
        paragraph_gap_threshold = avg_line_height * 1.5

        paragraphs: list[list[str]] = [[lines[0][2]]]
        for i in range(1, len(lines)):
            vertical_gap = lines[i][0] - lines[i - 1][0]
            if vertical_gap > paragraph_gap_threshold:
                paragraphs.append([lines[i][2]])
            else:
                paragraphs[-1].append(lines[i][2])

        return '\n\n'.join(' '.join(paragraph) for paragraph in paragraphs)
