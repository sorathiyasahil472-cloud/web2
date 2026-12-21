from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from app.core.dependencies import require_admin
from app.models.user import User
from app.utils.storage import get_storage_provider

router = APIRouter(prefix="/uploads", tags=["File Uploads"])


@router.post("/image", status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: UploadFile = File(...),
    folder: str = Form(default="products"),
    _: User = Depends(require_admin),
):
    """Admin: Upload a product, brand logo, brand banner, or category image."""
    storage = get_storage_provider()
    url = await storage.save_image(file, folder)
    return {"url": url, "folder": folder}
