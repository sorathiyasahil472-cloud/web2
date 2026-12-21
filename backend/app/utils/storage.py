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


class StorageProvider(ABC):
    """Abstract storage interface allowing seamless migration from local disk to cloud storage."""

    @abstractmethod
    async def save_image(self, file: UploadFile, folder: str) -> str:
        """Persist an uploaded image and return its public URL."""


class LocalStorageProvider(StorageProvider):
    """Local filesystem storage provider for development."""

    def __init__(self, base_dir: Path, max_size_mb: int = 5):
        self.base_dir = base_dir
        self.max_bytes = max_size_mb * 1024 * 1024
        self.base_dir.mkdir(parents=True, exist_ok=True)

    async def save_image(self, file: UploadFile, folder: str) -> str:
        if file.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported image format. Allowed: JPEG, PNG, WEBP, GIF, SVG.",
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
                detail=f"File exceeds maximum allowed size of {self.max_bytes // (1024 * 1024)} MB.",
            )

        safe_folder = re.sub(r"[^a-zA-Z0-9_-]", "", folder) or "general"
        target_dir = self.base_dir / safe_folder
        target_dir.mkdir(parents=True, exist_ok=True)

        ext = ALLOWED_IMAGE_TYPES[file.content_type]
        filename = f"{uuid.uuid4().hex}{ext}"
        destination = target_dir / filename
        destination.write_bytes(content)

        return f"/uploads/{safe_folder}/{filename}"


def get_storage_provider() -> StorageProvider:
    """Return configured storage provider (defaults to local storage)."""
    settings = get_settings()
    return LocalStorageProvider(
        base_dir=settings.upload_path,
        max_size_mb=settings.MAX_UPLOAD_SIZE_MB,
    )
