from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.outline import OutlineResponse
from app.services.outline_service import OutlineService

router = APIRouter(prefix="/outlines", tags=["outlines"])


@router.get("/{outline_id}", response_model=OutlineResponse)
def get_outline(outline_id: UUID, db: Session = Depends(get_db)) -> OutlineResponse:
    response = OutlineService(db).get_outline(outline_id)
    if response is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Outline not found")
    return response
