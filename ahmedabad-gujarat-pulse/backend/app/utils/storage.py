from abc import ABC, abstractmethod
from pathlib import Path
import re
import uuid

from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
    "image/svg+xml": ".svg",
}

EXT_TO_MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".svg": "image/svg+xml",
}


class StorageBackend(ABC):
    """Storage abstraction supporting local filesystem, DB persistence, and future AWS S3 integration."""

    @abstractmethod
    async def save(self, file: UploadFile, folder: str) -> tuple[str, str]:
        """Persist file and return (safe_filename, relative_url)."""

    @abstractmethod
    def delete(self, file_path: str) -> None:
        """Delete stored file by relative path."""


class LocalStorageBackend(StorageBackend):
    def __init__(self, base_dir: Path, max_size_mb: int = 5):
        self.base_dir = base_dir
        self.max_bytes = max_size_mb * 1024 * 1024
        self.base_dir.mkdir(parents=True, exist_ok=True)

    async def validate_and_read(self, file: UploadFile, folder: str) -> tuple[str, str, bytes, str]:
        content_type = (file.content_type or "").lower()
        if content_type not in ALLOWED_IMAGE_TYPES:
            ext_guess = Path(file.filename or "").suffix.lower()
            if ext_guess in EXT_TO_MIME:
                content_type = EXT_TO_MIME[ext_guess]
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Unsupported media type. Allowed: JPEG, PNG, WEBP, GIF, SVG.",
                )
        content = await file.read()
        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty.",
            )
        if len(content) > self.max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File exceeds {self.max_bytes // (1024 * 1024)} MB limit.",
            )

        safe_folder = re.sub(r"[^a-zA-Z0-9_-]", "", folder) or "general"
        target_dir = self.base_dir / safe_folder
        target_dir.mkdir(parents=True, exist_ok=True)

        ext = ALLOWED_IMAGE_TYPES[content_type]
        filename = f"{uuid.uuid4().hex}{ext}"
        (target_dir / filename).write_bytes(content)
        return filename, f"/uploads/{safe_folder}/{filename}", content, content_type

    async def save(self, file: UploadFile, folder: str) -> tuple[str, str]:
        filename, rel_url, _, _ = await self.validate_and_read(file, folder)
        return filename, rel_url

    def delete(self, file_path: str) -> None:
        rel = file_path.lstrip("/")
        if rel.startswith("uploads/"):
            rel = rel[len("uploads/") :]
        target = (self.base_dir / rel).resolve()
        if str(target).startswith(str(self.base_dir.resolve())) and target.is_file():
            target.unlink()


def get_storage_backend() -> StorageBackend:
    settings = get_settings()
    return LocalStorageBackend(
        base_dir=settings.upload_path,
        max_size_mb=settings.MAX_UPLOAD_SIZE_MB,
    )
