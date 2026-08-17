import cv2
import numpy as np


class ContourExtractor:
    def extract_largest(self, mask: np.ndarray) -> np.ndarray:
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        if not contours:
            raise ValueError("No body outline found after segmentation")

        contour = max(contours, key=cv2.contourArea)
        epsilon = 0.0025 * cv2.arcLength(contour, closed=True)
        simplified = cv2.approxPolyDP(contour, epsilon, closed=True)
        return simplified.reshape(-1, 2).astype(np.float32)
