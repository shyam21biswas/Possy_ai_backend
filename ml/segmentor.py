from pathlib import Path

import cv2
import numpy as np
import torch

from app.config import settings
from ml.detector import PersonDetection


class MODNetSegmentor:
    def __init__(self, model_path: str | None = None) -> None:
        self.model_path = Path(model_path or settings.modnet_model_path)
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        if self.model_path.exists():
            try:
                self.model = torch.jit.load(str(self.model_path), map_location=self.device)
                self.model.eval()
            except Exception:
                self.model = None

    def segment(self, image_bgr: np.ndarray, detection: PersonDetection) -> np.ndarray:
        if self.model is not None:
            return self._segment_with_modnet(image_bgr)
        return self._segment_with_grabcut(image_bgr, detection)

    def _segment_with_modnet(self, image_bgr: np.ndarray) -> np.ndarray:
        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        resized = cv2.resize(image_rgb, (512, 512), interpolation=cv2.INTER_AREA)
        tensor = torch.from_numpy(resized).float().permute(2, 0, 1).unsqueeze(0) / 255.0
        tensor = tensor.to(self.device)

        with torch.no_grad():
            matte = self.model(tensor)
            if isinstance(matte, (tuple, list)):
                matte = matte[-1]
            matte = matte.squeeze().detach().cpu().numpy()

        matte = cv2.resize(matte, (image_bgr.shape[1], image_bgr.shape[0]), interpolation=cv2.INTER_CUBIC)
        return (matte > 0.5).astype(np.uint8) * 255

    def _segment_with_grabcut(self, image_bgr: np.ndarray, detection: PersonDetection) -> np.ndarray:
        height, width = image_bgr.shape[:2]
        x1, y1, x2, y2 = detection.bbox_xyxy
        x1 = max(0, min(width - 1, x1))
        y1 = max(0, min(height - 1, y1))
        x2 = max(x1 + 1, min(width, x2))
        y2 = max(y1 + 1, min(height, y2))

        mask = np.zeros((height, width), np.uint8)
        bgd_model = np.zeros((1, 65), np.float64)
        fgd_model = np.zeros((1, 65), np.float64)
        cv2.grabCut(image_bgr, mask, (x1, y1, x2 - x1, y2 - y1), bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
        binary = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
        kernel = np.ones((5, 5), np.uint8)
        return cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
