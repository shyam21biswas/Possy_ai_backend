from uuid import UUID

import cv2
import numpy as np

from ml.contour_extractor import ContourExtractor
from ml.detector import YoloPersonDetector
from ml.segmentor import MODNetSegmentor
from ml.smoother import SplineSmoother


class OutlinePipeline:
    def __init__(self) -> None:
        self.detector = YoloPersonDetector()
        self.segmentor = MODNetSegmentor()
        self.contours = ContourExtractor()
        self.smoother = SplineSmoother()

    def extract(self, image_bytes: bytes, photo_id: UUID, outline_id: UUID) -> dict:
        image = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError("Unable to decode image")

        height, width = image.shape[:2]
        detection = self.detector.detect(image)
        mask = self.segmentor.segment(image, detection)
        contour = self.contours.extract_largest(mask)
        points = self.smoother.smooth_and_normalize(contour, width=width, height=height)

        return {
            "outline_id": str(outline_id),
            "photo_id": str(photo_id),
            "version": "v1",
            "width": width,
            "height": height,
            "points": points,
        }
