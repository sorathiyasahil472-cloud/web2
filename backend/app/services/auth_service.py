from datetime import datetime, timezone
import uuid

from fastapi import HTTPException, status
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
from app.models.shopping import Cart, Wishlist
from app.models.user import User, UserAddress
from app.repositories.user_repo import UserRepository
from app.schemas.auth import (
    AddressCreateRequest,
    AddressUpdateRequest,
    LoginRequest,
    RegisterRequest,
    UpdateProfileRequest,
)
from app.utils.serializers import serialize_address, serialize_user


class AuthService:
    """Authentication, token lifecycle, profile, and address management."""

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

        customer_role = self.repo.ensure_role(
            "Customer", "Standard shopper with cart, wishlist, and order access."
        )
        jti = uuid.uuid4().hex
        user = User(
            role_id=customer_role.id,
            name=payload.name.strip(),
            email=email,
            phone=(payload.phone or "").strip(),
            password_hash=hash_password(payload.password),
            tier="Vault Member",
            refresh_token_jti=jti,
            last_login_at=datetime.now(timezone.utc),
        )
        self.db.add(user)
        self.db.flush()

        self.db.add(Cart(user_id=user.id))
        self.db.add(Wishlist(user_id=user.id))
        self.db.commit()

        user = self.repo.get_by_id(user.id)
        return self._build_auth_response(user)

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
                detail="This account has been deactivated.",
            )

        user.refresh_token_jti = uuid.uuid4().hex
        user.last_login_at = datetime.now(timezone.utc)
        self.db.commit()
        user = self.repo.get_by_id(user.id)
        return self._build_auth_response(user)

    def refresh_tokens(self, refresh_token: str) -> dict:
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
                detail="Session is no longer valid.",
            )
        user.refresh_token_jti = uuid.uuid4().hex
        self.db.commit()
        user = self.repo.get_by_id(user.id)
        return self._build_auth_response(user)

    def logout(self, user: User) -> dict:
        user.refresh_token_jti = None
        self.db.commit()
        return {"ok": True, "message": "Logged out successfully."}

    def forgot_password(self, email: str) -> dict:
        user = self.repo.get_by_email(email)
        response = {
            "ok": True,
            "message": "If an account exists for that email, recovery instructions have been dispatched.",
        }
        if user and self.settings.APP_ENV != "production":
            response["reset_token"] = create_password_reset_token(str(user.id))
        return response

    def reset_password(self, token: str, new_password: str) -> dict:
        decoded = decode_token(token, refresh=False)
        if (
            not decoded
            or decoded.get("type") != "password_reset"
            or not decoded.get("sub")
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired password reset token.",
            )
        user = self.repo.get_by_id(uuid.UUID(decoded["sub"]))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User account not found.",
            )
        user.password_hash = hash_password(new_password)
        user.refresh_token_jti = None
        self.db.commit()
        return {"ok": True, "message": "Password has been reset successfully."}

    def update_profile(self, user: User, payload: UpdateProfileRequest) -> dict:
        if payload.email is not None:
            normalized = payload.email.lower().strip()
            existing = self.repo.get_by_email(normalized)
            if existing and existing.id != user.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Email is already in use by another account.",
                )
            user.email = normalized
        if payload.name is not None:
            user.name = payload.name.strip()
        if payload.phone is not None:
            user.phone = payload.phone.strip()
        self.db.commit()
        updated = self.repo.get_by_id(user.id)
        return serialize_user(updated)

    def list_addresses(self, user: User) -> list:
        return [serialize_address(a) for a in self.repo.list_addresses(user.id)]

    def create_address(self, user: User, payload: AddressCreateRequest) -> dict:
        if payload.isDefault:
            self.repo.clear_default_addresses(user.id)
        address = UserAddress(
            user_id=user.id,
            label=payload.label,
            full_name=payload.fullName,
            phone=payload.phone,
            line1=payload.line1,
            line2=payload.line2 or "",
            city=payload.city,
            state=payload.state or "",
            postal_code=payload.postalCode,
            country=payload.country,
            is_default=payload.isDefault,
        )
        self.db.add(address)
        self.db.commit()
        self.db.refresh(address)
        return serialize_address(address)

    def update_address(
        self, user: User, address_id: uuid.UUID, payload: AddressUpdateRequest
    ) -> dict:
        address = self.repo.get_address(user.id, address_id)
        if not address:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Address not found."
            )
        if payload.isDefault is True:
            self.repo.clear_default_addresses(user.id)

        field_map = {
            "label": "label",
            "fullName": "full_name",
            "phone": "phone",
            "line1": "line1",
            "line2": "line2",
            "city": "city",
            "state": "state",
            "postalCode": "postal_code",
            "country": "country",
            "isDefault": "is_default",
        }
        for schema_field, model_field in field_map.items():
            val = getattr(payload, schema_field)
            if val is not None:
                setattr(address, model_field, val)

        self.db.commit()
        self.db.refresh(address)
        return serialize_address(address)

    def delete_address(self, user: User, address_id: uuid.UUID) -> dict:
        address = self.repo.get_address(user.id, address_id)
        if not address:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Address not found."
            )
        self.db.delete(address)
        self.db.commit()
        return {"ok": True}

    def _build_auth_response(self, user: User) -> dict:
        role_name = user.role.name if user.role else "Customer"
        access_token = create_access_token(
            subject=str(user.id),
            role=role_name,
            extra_claims={"email": user.email, "name": user.name},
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
