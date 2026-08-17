from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.enums import ProcessingStatus


class UploadResponse(BaseModel):
    photo_id: UUID
    outline_id: UUID
    status: ProcessingStatus
    quality_report: dict = Field(default_factory=dict)


class PhotoStatusResponse(BaseModel):
    photo_id: UUID
    outline_id: UUID | None = None
    photo_status: ProcessingStatus
    outline_status: ProcessingStatus | None = None
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime
