from fastapi import APIRouter

from app.schemas.session import MatchRequest, MatchResponse
from app.services.pose_matcher import PoseMatcher

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("/match", response_model=MatchResponse)
def match_pose(payload: MatchRequest) -> MatchResponse:
    return PoseMatcher().match(payload)
