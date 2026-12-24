from pathlib import Path
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_staff
from app.models.media import Media
from app.models.user import User
from app.utils.storage import LocalStorageBackend, get_storage_backend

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
    if isinstance(storage, LocalStorageBackend):
        filename, relative_url, content_bytes, content_type = await storage.validate_and_read(
            file, folder
        )
    else:
        filename, relative_url = await storage.save(file, folder)
        await file.seek(0)
        content_bytes = await file.read()
        content_type = file.content_type or "image/jpeg"

    media = Media(
        file_name=filename,
        file_path=relative_url,
        file_type=content_type,
        byte_size=len(content_bytes) if content_bytes else None,
        binary_data=content_bytes or None,
        uploaded_by=current_user.id,
    )
    db.add(media)
    db.commit()
    db.refresh(media)

    proto = (request.headers.get("x-forwarded-proto") or request.url.scheme or "https").split(",")[0].strip()
    host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or request.url.netloc).split(",")[0].strip()
    permanent_rel = f"/api/v1/media/file/{media.id}"
    full_url = f"{proto}://{host}{permanent_rel}" if host else permanent_rel
    return {
        "id": str(media.id),
        "file_name": media.file_name,
        "file_path": permanent_rel,
        "url": full_url,
        "file_type": media.file_type,
    }


@router.get("/file/{media_id}", include_in_schema=True)
def get_media_file(media_id: uuid.UUID, db: Session = Depends(get_db)):
    """Serve permanently stored uploaded media directly from PostgreSQL (with disk fallback)."""
    media = db.get(Media, media_id)
    if not media:
        raise HTTPException(status_code=404, detail="Media file not found.")
    data = media.binary_data
    if not data:
        settings = get_settings()
        rel = (media.file_path or "").lstrip("/")
        if rel.startswith("uploads/"):
            rel = rel[len("uploads/") :]
        disk_path = (settings.upload_path / rel).resolve()
        if str(disk_path).startswith(str(settings.upload_path.resolve())) and disk_path.is_file():
            data = disk_path.read_bytes()
    if not data:
        raise HTTPException(status_code=404, detail="Media content unavailable.")
    return Response(
        content=data,
        media_type=media.file_type or "image/jpeg",
        headers={"Cache-Control": "public, max-age=31536000, immutable"},
    )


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
