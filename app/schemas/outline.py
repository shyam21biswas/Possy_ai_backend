from uuid import UUID

from pydantic import BaseModel, Field

from app.models.enums import ProcessingStatus


class Point(BaseModel):
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)


class OutlinePayload(BaseModel):
    outline_id: UUID
    photo_id: UUID
    version: str = "v1"
    width: int
    height: int
    points: list[Point]


class OutlineResponse(BaseModel):
    outline_id: UUID
    status: ProcessingStatus
    payload: OutlinePayload | None = None
    error_message: str | None = None
