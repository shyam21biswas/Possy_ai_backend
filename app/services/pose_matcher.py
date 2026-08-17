import math

from app.schemas.session import BlazePoseKeypoint, MatchRequest, MatchResponse
from app.services.cache import OutlineCache


class PoseMatcher:
    key_pairs = [
        ("left_shoulder", "right_shoulder"),
        ("left_hip", "right_hip"),
        ("left_shoulder", "left_hip"),
        ("right_shoulder", "right_hip"),
        ("left_elbow", "left_wrist"),
        ("right_elbow", "right_wrist"),
        ("left_knee", "left_ankle"),
        ("right_knee", "right_ankle"),
    ]

    def match(self, payload: MatchRequest) -> MatchResponse:
        if payload.session_id and payload.outline_id:
            OutlineCache().bind_session_outline(payload.session_id, str(payload.outline_id))

        visible = {kp.name: kp for kp in payload.keypoints if kp.visibility >= 0.5}
        if len(visible) < 8:
            return MatchResponse(score=0.0, feedback=["Move fully into frame"])

        center_score = self._center_score(visible)
        symmetry_score = self._symmetry_score(visible)
        coverage_score = min(1.0, len(visible) / 33)
        score = max(0.0, min(1.0, 0.45 * center_score + 0.35 * symmetry_score + 0.2 * coverage_score))

        feedback: list[str] = []
        if center_score < 0.7:
            feedback.append("Center your body in the guide")
        if symmetry_score < 0.65:
            feedback.append("Match shoulder and hip angle more closely")
        if coverage_score < 0.7:
            feedback.append("Make more joints visible to the camera")
        if not feedback:
            feedback.append("Great alignment")

        return MatchResponse(score=round(score, 3), feedback=feedback)

    def _center_score(self, points: dict[str, BlazePoseKeypoint]) -> float:
        xs = [p.x for p in points.values()]
        ys = [p.y for p in points.values()]
        cx = (min(xs) + max(xs)) / 2
        cy = (min(ys) + max(ys)) / 2
        distance = math.dist((cx, cy), (0.5, 0.5))
        return max(0.0, 1.0 - distance * 2)

    def _symmetry_score(self, points: dict[str, BlazePoseKeypoint]) -> float:
        distances = []
        for left_name, right_name in self.key_pairs:
            left = points.get(left_name)
            right = points.get(right_name)
            if left and right:
                distances.append(abs(left.y - right.y))
        if not distances:
            return 0.0
        avg = sum(distances) / len(distances)
        return max(0.0, 1.0 - avg * 3)
