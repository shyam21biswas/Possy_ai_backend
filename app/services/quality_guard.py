from dataclasses import dataclass, field

import cv2
import numpy as np

from app.config import settings


@dataclass
class QualityReport:
    passed: bool
    checks: dict[str, float | int | bool | str] = field(default_factory=dict)
    failures: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {"passed": self.passed, "checks": self.checks, "failures": self.failures}


class QualityGuard:
    supported_content_types = {"image/jpeg", "image/png", "image/webp"}

    def evaluate(self, content: bytes, content_type: str | None) -> QualityReport:
        failures: list[str] = []
        checks: dict[str, float | int | bool | str] = {
            "file_size_bytes": len(content),
            "content_type": content_type or "unknown",
        }

        if content_type not in self.supported_content_types:
            failures.append("Unsupported image type")

        if len(content) > settings.max_upload_bytes:
            failures.append("File is too large")

        image = cv2.imdecode(np.frombuffer(content, np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            failures.append("File is not a readable image")
            return QualityReport(passed=False, checks=checks, failures=failures)

        height, width = image.shape[:2]
        checks["width"] = width
        checks["height"] = height

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        brightness = float(np.mean(gray))
        blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        checks["brightness"] = round(brightness, 2)
        checks["laplacian_variance"] = round(blur_score, 2)

        if blur_score < settings.min_laplacian_variance:
            failures.append("Image is too blurry")
        if brightness < settings.min_brightness:
            failures.append("Image is too dark")
        if brightness > settings.max_brightness:
            failures.append("Image is too bright")

        crop_ratio = self._estimate_body_crop_ratio(gray)
        checks["estimated_body_crop_ratio"] = round(crop_ratio, 3)
        if crop_ratio < settings.min_body_crop_ratio:
            failures.append("Person appears too small or body crop is unclear")

        return QualityReport(passed=not failures, checks=checks, failures=failures)

    def _estimate_body_crop_ratio(self, gray: np.ndarray) -> float:
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)
        kernel = np.ones((7, 7), np.uint8)
        closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return 0.0

        largest = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest)
        image_area = gray.shape[0] * gray.shape[1]
        return float((w * h) / image_area) if image_area else 0.0
