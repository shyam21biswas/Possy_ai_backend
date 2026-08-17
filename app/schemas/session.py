from uuid import UUID

from pydantic import BaseModel, Field


class BlazePoseKeypoint(BaseModel):
    name: str
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    z: float | None = None
    visibility: float = Field(default=1, ge=0, le=1)


class MatchRequest(BaseModel):
    session_id: str | None = None
    outline_id: UUID | None = None
    keypoints: list[BlazePoseKeypoint]


class MatchResponse(BaseModel):
    score: float = Field(ge=0, le=1)
    feedback: list[str]
