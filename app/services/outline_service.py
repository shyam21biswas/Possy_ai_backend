from uuid import UUID

from sqlalchemy.orm import Session

from app.models import Outline
from app.models.enums import ProcessingStatus
from app.schemas.outline import OutlinePayload, OutlineResponse
from app.services.cache import OutlineCache
from app.services.storage import S3Storage


class OutlineService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.storage = S3Storage()
        self.cache = OutlineCache()

    def get_outline(self, outline_id: UUID) -> OutlineResponse | None:
        outline = self.db.query(Outline).filter(Outline.id == outline_id).one_or_none()
        if outline is None:
            return None

        payload = None
        if outline.status == ProcessingStatus.completed and outline.storage_key:
            cached = self.cache.get_outline(str(outline_id))
            data = cached or self.storage.get_json(outline.storage_key)
            if not cached:
                self.cache.set_outline(str(outline_id), data)
            payload = OutlinePayload.model_validate(data)

        return OutlineResponse(outline_id=outline.id, status=outline.status, payload=payload, error_message=outline.error_message)
