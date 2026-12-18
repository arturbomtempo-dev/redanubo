from __future__ import annotations

import numpy as np

_MIN_CONFIDENCE = 0.3
_READER = None


def _get_reader():
    global _READER
    if _READER is None:
        import easyocr

        _READER = easyocr.Reader(['pt', 'en'], gpu=False, verbose=False)
    return _READER


class OCRAdapter:
    def extract_text(self, image: np.ndarray) -> str:
        reader = _get_reader()
        detections = reader.readtext(image, detail=1, paragraph=False)
        return self._assemble_paragraphs(detections)

    def _assemble_paragraphs(self, detections: list) -> str:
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
