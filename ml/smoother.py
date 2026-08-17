import numpy as np


class SplineSmoother:
    def __init__(self, samples_per_segment: int = 4, max_points: int = 512) -> None:
        self.samples_per_segment = samples_per_segment
        self.max_points = max_points

    def smooth_and_normalize(self, points: np.ndarray, width: int, height: int) -> list[dict[str, float]]:
        if len(points) < 4:
            raise ValueError("Contour has too few points to smooth")

        smoothed = self._closed_catmull_rom(points)
        if len(smoothed) > self.max_points:
            indices = np.linspace(0, len(smoothed) - 1, self.max_points).astype(int)
            smoothed = smoothed[indices]

        normalized = np.column_stack(
            [
                np.clip(smoothed[:, 0] / max(width - 1, 1), 0, 1),
                np.clip(smoothed[:, 1] / max(height - 1, 1), 0, 1),
            ]
        )
        return [{"x": round(float(x), 6), "y": round(float(y), 6)} for x, y in normalized]

    def _closed_catmull_rom(self, points: np.ndarray) -> np.ndarray:
        output = []
        count = len(points)
        for i in range(count):
            p0 = points[(i - 1) % count]
            p1 = points[i]
            p2 = points[(i + 1) % count]
            p3 = points[(i + 2) % count]
            for t in np.linspace(0, 1, self.samples_per_segment, endpoint=False):
                t2 = t * t
                t3 = t2 * t
                point = 0.5 * (
                    (2 * p1)
                    + (-p0 + p2) * t
                    + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t3
                )
                output.append(point)
        return np.asarray(output, dtype=np.float32)
