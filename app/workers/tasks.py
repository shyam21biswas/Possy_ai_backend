from uuid import UUID

from app.celery_app import celery_app
from app.config import settings
from app.database import SessionLocal
from app.models import Outline, Photo, ProcessingStatus
from app.services.cache import OutlineCache
from app.services.storage import S3Storage
from ml.pipeline import OutlinePipeline


@celery_app.task(name="app.workers.tasks.process_outline", bind=True, max_retries=1)
def process_outline(self, photo_id: str, outline_id: str) -> None:
    db = SessionLocal()
    storage = S3Storage()
    cache = OutlineCache()
    pipeline = OutlinePipeline()

    try:
        photo = db.get(Photo, UUID(photo_id))
        outline = db.get(Outline, UUID(outline_id))
        if photo is None or outline is None:
            return

        photo.status = ProcessingStatus.processing
        outline.status = ProcessingStatus.processing
        db.commit()

        raw_photo = storage.get_bytes(photo.storage_key)
        payload = pipeline.extract(raw_photo, photo_id=photo.id, outline_id=outline.id)
        outline_key = f"{settings.outline_prefix}/{outline.id}.json"

        storage.put_json(outline_key, payload)
        cache.set_outline(str(outline.id), payload)

        outline.storage_key = outline_key
        outline.points_count = len(payload["points"])
        outline.status = ProcessingStatus.completed
        outline.error_message = None
        photo.status = ProcessingStatus.completed
        db.commit()
    except Exception as exc:
        db.rollback()
        photo = db.get(Photo, UUID(photo_id))
        outline = db.get(Outline, UUID(outline_id))
        if photo is not None:
            photo.status = ProcessingStatus.failed
        if outline is not None:
            outline.status = ProcessingStatus.failed
            outline.error_message = str(exc)
        db.commit()
        raise
    finally:
        db.close()
