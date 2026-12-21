from fastapi import APIRouter, Depends, File, Form, Request, UploadFile, status

from app.core.dependencies import require_admin
from app.models.user import User
from app.utils.storage import get_storage_provider

router = APIRouter(prefix="/uploads", tags=["File Uploads"])


@router.post("/image", status_code=status.HTTP_201_CREATED)
async def upload_image(
    request: Request,
    file: UploadFile = File(...),
    folder: str = Form(default="products"),
    _: User = Depends(require_admin),
):
    """Admin: Upload a product, brand logo, brand banner, or category image."""
    storage = get_storage_provider()
    relative_url = await storage.save_image(file, folder)
    proto = request.headers.get("x-forwarded-proto") or request.url.scheme
    host = request.headers.get("host") or request.url.netloc
    full_url = (
        f"{proto}://{host}{relative_url}"
        if host and relative_url.startswith("/")
        else relative_url
    )
    return {"url": full_url, "path": relative_url, "folder": folder}
