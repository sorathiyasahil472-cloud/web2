from datetime import datetime, timezone
import uuid

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    create_password_reset_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.article import ArticleView
from app.models.bookmark import Bookmark
from app.models.notification import Notification
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    RegisterRequest,
    UpdateProfileRequest,
)
from app.utils.serializers import serialize_user


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)
        self.settings = get_settings()

    def register(self, payload: RegisterRequest) -> dict:
        email = payload.email.lower().strip()
        if self.repo.get_by_email(email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this email already exists.",
            )
        reader_role = self.repo.ensure_role(
            "Reader", "Read articles, bookmark stories, and manage profile."
        )
        user = User(
            full_name=payload.name.strip(),
            email=email,
            password_hash=hash_password(payload.password),
            phone=(payload.phone or "").strip(),
            city=payload.city.strip() or "Ahmedabad",
            preferred_language=payload.preferred_language,
            role_id=reader_role.id,
            refresh_token_jti=uuid.uuid4().hex,
            last_login_at=datetime.now(timezone.utc),
        )
        self.db.add(user)
        self.db.flush()
        self.db.add(
            Notification(
                user_id=user.id,
                title="Welcome to Ahmedabad & Gujarat Pulse",
                message="Your reader account is active. Bookmark stories and customize your city bureau.",
                notification_type="welcome",
            )
        )
        self.db.commit()
        return self._auth_payload(self.repo.get_by_id(user.id))

    def login(self, payload: LoginRequest) -> dict:
        user = self.repo.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This account is inactive.",
            )
        user.refresh_token_jti = uuid.uuid4().hex
        user.last_login_at = datetime.now(timezone.utc)
        self.db.commit()
        return self._auth_payload(self.repo.get_by_id(user.id))

    def refresh(self, refresh_token: str) -> dict:
        decoded = decode_token(refresh_token, refresh=True)
        if not decoded or decoded.get("type") != "refresh" or not decoded.get("sub"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token.",
            )
        user = self.repo.get_by_id(uuid.UUID(decoded["sub"]))
        if not user or not user.is_active or not user.refresh_token_jti:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh session invalid.",
            )
        user.refresh_token_jti = uuid.uuid4().hex
        self.db.commit()
        return self._auth_payload(self.repo.get_by_id(user.id))

    def logout(self, user: User) -> dict:
        user.refresh_token_jti = None
        self.db.commit()
        return {"ok": True, "message": "Logged out successfully."}

    def update_profile(self, user: User, payload: UpdateProfileRequest) -> dict:
        new_name = payload.full_name or payload.name
        if new_name is not None:
            user.full_name = new_name.strip()
        if payload.city is not None:
            user.city = payload.city.strip()
        if payload.phone is not None:
            user.phone = payload.phone.strip()
        if payload.preferred_language is not None:
            user.preferred_language = payload.preferred_language
        if payload.profile_image is not None:
            user.profile_image = payload.profile_image
        self.db.commit()
        return serialize_user(self.repo.get_by_id(user.id))

    def change_password(self, user: User, payload: ChangePasswordRequest) -> dict:
        if not verify_password(payload.current_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect.",
            )
        user.password_hash = hash_password(payload.new_password)
        user.refresh_token_jti = None
        self.db.commit()
        return {"ok": True, "message": "Password changed successfully."}

    def forgot_password(self, email: str) -> dict:
        user = self.repo.get_by_email(email)
        res = {
            "ok": True,
            "message": "If an account exists for that email, reset instructions have been generated.",
        }
        if user and self.settings.APP_ENV != "production":
            res["reset_token"] = create_password_reset_token(str(user.id))
        return res

    def reset_password(self, token: str, new_password: str) -> dict:
        decoded = decode_token(token, refresh=False)
        if not decoded or decoded.get("type") != "password_reset" or not decoded.get("sub"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired password reset token.",
            )
        user = self.repo.get_by_id(uuid.UUID(decoded["sub"]))
        if not user:
            raise HTTPException(status_code=404, detail="User not found.")
        user.password_hash = hash_password(new_password)
        user.refresh_token_jti = None
        self.db.commit()
        return {"ok": True, "message": "Password reset successfully."}

    def get_activity(self, user: User) -> dict:
        bookmarks_count = int(
            self.db.scalar(
                select(func.count(Bookmark.id)).where(Bookmark.user_id == user.id)
            )
            or 0
        )
        views_count = int(
            self.db.scalar(
                select(func.count(ArticleView.id)).where(ArticleView.user_id == user.id)
            )
            or 0
        )
        unread_notifications = int(
            self.db.scalar(
                select(func.count(Notification.id)).where(
                    Notification.user_id == user.id, Notification.is_read.is_(False)
                )
            )
            or 0
        )
        return {
            "bookmarksCount": bookmarks_count,
            "articlesReadCount": views_count,
            "unreadNotifications": unread_notifications,
            "lastLoginAt": user.last_login_at.isoformat() if user.last_login_at else None,
        }

    def _auth_payload(self, user: User) -> dict:
        role_name = user.role.role_name if user.role else "Reader"
        access_token = create_access_token(
            subject=str(user.id),
            role=role_name,
            extra_claims={"email": user.email, "name": user.full_name},
        )
        refresh_token = create_refresh_token(subject=str(user.id), role=role_name)
        serialized = serialize_user(user)
        return {
            **serialized,
            "token": access_token,
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": serialized,
        }
