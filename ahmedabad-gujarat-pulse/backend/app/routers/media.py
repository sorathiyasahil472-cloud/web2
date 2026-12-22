import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_staff
from app.models.media import Media
from app.models.user import User
from app.utils.storage import get_storage_backend

router = APIRouter(prefix="/media", tags=["Media Uploads"])


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_media(
    request: Request,
    file: UploadFile = File(...),
    folder: str = Form(default="articles"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    role_name = current_user.role.role_name if current_user.role else "Reader"
    if folder != "profiles" and role_name == "Reader":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Readers can only upload profile pictures.",
        )

    storage = get_storage_backend()
    filename, relative_url = await storage.save(file, folder)
    media = Media(
        file_name=filename,
        file_path=relative_url,
        file_type=file.content_type or "image/jpeg",
        uploaded_by=current_user.id,
    )
    db.add(media)
    db.commit()
    db.refresh(media)

    proto = request.headers.get("x-forwarded-proto") or request.url.scheme
    host = request.headers.get("host") or request.url.netloc
    full_url = f"{proto}://{host}{relative_url}" if host else relative_url
    return {
        "id": str(media.id),
        "file_name": media.file_name,
        "file_path": media.file_path,
        "url": full_url,
        "file_type": media.file_type,
    }


@router.get("")
def list_media(
    _: User = Depends(require_staff),
    db: Session = Depends(get_db),
):
    items = db.scalars(select(Media).order_by(Media.created_at.desc()).limit(100)).all()
    return [
        {
            "id": str(m.id),
            "file_name": m.file_name,
            "file_path": m.file_path,
            "file_type": m.file_type,
            "created_at": m.created_at.isoformat() if m.created_at else None,
        }
        for m in items
    ]


@router.delete("/{media_id}")
def delete_media(
    media_id: uuid.UUID,
    _: User = Depends(require_staff),
    db: Session = Depends(get_db),
):
    media = db.get(Media, media_id)
    if not media:
        raise HTTPException(status_code=404, detail="Media item not found.")
    get_storage_backend().delete(media.file_path)
    db.delete(media)
    db.commit()
    return {"ok": True}
