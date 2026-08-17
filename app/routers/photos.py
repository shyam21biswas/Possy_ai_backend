from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.photo import PhotoStatusResponse, UploadResponse
from app.services.photo_service import PhotoService

router = APIRouter(prefix="/photos", tags=["photos"])


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_photo(file: UploadFile = File(...), db: Session = Depends(get_db)) -> UploadResponse:
    content = await file.read()
    try:
        return PhotoService(db).upload_photo(file=file, content=content)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.get("/{photo_id}/status", response_model=PhotoStatusResponse)
def get_photo_status(photo_id: UUID, db: Session = Depends(get_db)) -> PhotoStatusResponse:
    response = PhotoService(db).get_status(photo_id)
    if response is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found")
    return response
