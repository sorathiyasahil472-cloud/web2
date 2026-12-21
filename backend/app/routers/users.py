import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.features import Notification
from app.models.user import User
from app.schemas.auth import UpdateProfileRequest
from app.services.auth_service import AuthService
from app.utils.serializers import serialize_user

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me")
def get_current_profile(current_user: User = Depends(get_current_user)):
    """Return the authenticated user's profile."""
    return serialize_user(current_user)


@router.patch("/me")
def update_current_profile(
    payload: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update the authenticated user's name, email, or phone."""
    return AuthService(db).update_profile(current_user, payload)


@router.get("/me/notifications")
def list_my_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return notifications for the authenticated user."""
    rows = db.scalars(
        select(Notification)
        .where(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(30)
    ).all()
    return [
        {
            "id": str(n.id),
            "title": n.title,
            "message": n.message,
            "category": n.category,
            "isRead": n.is_read,
            "createdAt": n.created_at.isoformat() if n.created_at else None,
        }
        for n in rows
    ]


@router.patch("/me/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark a notification as read."""
    notif = db.scalar(
        select(Notification).where(
            Notification.id == notification_id,
            Notification.user_id == current_user.id,
        )
    )
    if notif:
        notif.is_read = True
        db.commit()
    return {"ok": True}
