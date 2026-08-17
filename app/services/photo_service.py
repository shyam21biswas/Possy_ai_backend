import uuid
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy.orm import Session, selectinload

from app.celery_app import celery_app
from app.config import settings
from app.models import Outline, Photo, ProcessingStatus
from app.schemas.photo import PhotoStatusResponse, UploadResponse
from app.services.quality_guard import QualityGuard
from app.services.storage import S3Storage


class PhotoService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.storage = S3Storage()
        self.quality_guard = QualityGuard()

    def upload_photo(self, file: UploadFile, content: bytes) -> UploadResponse:
        report = self.quality_guard.evaluate(content, file.content_type)
        if not report.passed:
            raise ValueError("; ".join(report.failures))

        photo_id = uuid.uuid4()
        outline_id = uuid.uuid4()
        photo = Photo(
            id=photo_id,
            original_filename=file.filename or "upload",
            content_type=file.content_type or "application/octet-stream",
            size_bytes=len(content),
            storage_key=f"{settings.raw_photo_prefix}/{photo_id}",
            status=ProcessingStatus.queued,
            quality_report=report.as_dict(),
        )
        self.db.add(photo)

        outline = Outline(id=outline_id, photo_id=photo.id, status=ProcessingStatus.queued)
        self.db.add(outline)

        self.storage.put_bytes(photo.storage_key, content, photo.content_type)
        self.db.commit()
        celery_app.send_task("app.workers.tasks.process_outline", args=[str(photo.id), str(outline.id)], queue="gpu")

        return UploadResponse(
            photo_id=photo.id,
            outline_id=outline.id,
            status=outline.status,
            quality_report=report.as_dict(),
        )

    def get_status(self, photo_id: UUID) -> PhotoStatusResponse | None:
        photo = (
            self.db.query(Photo)
            .options(selectinload(Photo.outline))
            .filter(Photo.id == photo_id)
            .one_or_none()
        )
        if photo is None:
            return None

        outline = photo.outline
        return PhotoStatusResponse(
            photo_id=photo.id,
            outline_id=outline.id if outline else None,
            photo_status=photo.status,
            outline_status=outline.status if outline else None,
            error_message=outline.error_message if outline else None,
            created_at=photo.created_at,
            updated_at=photo.updated_at,
        )
