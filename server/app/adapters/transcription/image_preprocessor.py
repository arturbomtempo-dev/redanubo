import cv2
import numpy as np

from app.exceptions.base import DomainValidationError


class ImagePreprocessor:
    """
    Prepares an image for OCR by applying a sequence of enhancement steps:
    grayscale conversion, deskew, denoising, contrast enhancement, and upscaling.
    """

    def preprocess(self, image_bytes: bytes) -> np.ndarray:
        """Apply the full preprocessing pipeline and return an enhanced image array."""
        image = self._decode(image_bytes)
        image = self._to_grayscale(image)
        image = self._deskew(image)
        image = self._denoise(image)
        image = self._enhance_contrast(image)
        image = self._upscale_if_small(image)
        return image

    def _decode(self, image_bytes: bytes) -> np.ndarray:
        buffer = np.frombuffer(image_bytes, dtype=np.uint8)
        image = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
        if image is None:
            raise DomainValidationError(
                'Could not decode image. '
                'Ensure the file is a valid image (JPEG, PNG, BMP, TIFF, WebP).'
            )
        return image

    def _to_grayscale(self, image: np.ndarray) -> np.ndarray:
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    def _deskew(self, image: np.ndarray) -> np.ndarray:
        """Correct slight rotation using Hough line detection."""
        edges = cv2.Canny(image, 50, 150, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi / 180, threshold=100)

        if lines is None:
            return image

        angles = []
        for line in lines[: min(20, len(lines))]:
            theta = line[0][1]
            angle = (theta - np.pi / 2) * 180 / np.pi
            if abs(angle) < 45:
                angles.append(angle)

        if not angles:
            return image

        median_angle = float(np.median(angles))
        if abs(median_angle) < 0.5:
            return image

        height, width = image.shape[:2]
        center = (width // 2, height // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, median_angle, 1.0)
        return cv2.warpAffine(
            image,
            rotation_matrix,
            (width, height),
            flags=cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REPLICATE,
        )

    def _denoise(self, image: np.ndarray) -> np.ndarray:
        return cv2.fastNlMeansDenoising(image, h=10)

    def _enhance_contrast(self, image: np.ndarray) -> np.ndarray:
        """
        Apply CLAHE for adaptive contrast enhancement,
        better than global thresholding for handwriting.
        """
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        return clahe.apply(image)

    def _upscale_if_small(self, image: np.ndarray, min_width: int = 1200) -> np.ndarray:
        height, width = image.shape[:2]
        if width < min_width:
            scale = min_width / width
            new_size = (int(width * scale), int(height * scale))
            return cv2.resize(image, new_size, interpolation=cv2.INTER_CUBIC)
        return image
