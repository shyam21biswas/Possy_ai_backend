from dataclasses import dataclass

import numpy as np
from ultralytics import YOLO

from app.config import settings


@dataclass(frozen=True)
class PersonDetection:
    bbox_xyxy: tuple[int, int, int, int]
    confidence: float


class YoloPersonDetector:
    def __init__(self, model_path: str | None = None) -> None:
        self.model = YOLO(model_path or settings.yolo_model_path)

    def detect(self, image_bgr: np.ndarray) -> PersonDetection:
        results = self.model.predict(image_bgr, verbose=False)
        candidates: list[PersonDetection] = []

        for result in results:
            if result.boxes is None:
                continue
            boxes = result.boxes
            for xyxy, conf, cls in zip(boxes.xyxy.cpu().numpy(), boxes.conf.cpu().numpy(), boxes.cls.cpu().numpy()):
                if int(cls) != 0:
                    continue
                x1, y1, x2, y2 = [int(round(v)) for v in xyxy]
                candidates.append(PersonDetection((x1, y1, x2, y2), float(conf)))

        if not candidates:
            raise ValueError("No person detected in reference photo")

        return max(candidates, key=lambda item: item.confidence)
