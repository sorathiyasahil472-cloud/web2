from typing import List, Optional
import uuid

from sqlalchemy import select, update
from sqlalchemy.orm import Session, selectinload

from app.models.user import User, UserAddress, UserRole


class UserRepository:
    """Repository for User, UserRole, and UserAddress operations."""

    def __init__(self, db: Session):
        self.db = db

    def get_role_by_name(self, name: str) -> Optional[UserRole]:
        return self.db.scalar(select(UserRole).where(UserRole.name == name))

    def ensure_role(self, name: str, description: str = "") -> UserRole:
        role = self.get_role_by_name(name)
        if not role:
            role = UserRole(name=name, description=description)
            self.db.add(role)
            self.db.flush()
        return role

    def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        return self.db.scalar(
            select(User)
            .options(selectinload(User.role))
            .where(User.id == user_id)
        )

    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.scalar(
            select(User)
            .options(selectinload(User.role))
            .where(User.email == email.lower().strip())
        )

    def list_users(self, skip: int = 0, limit: int = 50) -> List[User]:
        return list(
            self.db.scalars(
                select(User)
                .options(selectinload(User.role))
                .order_by(User.created_at.desc())
                .offset(skip)
                .limit(limit)
            ).all()
        )

    def list_addresses(self, user_id: uuid.UUID) -> List[UserAddress]:
        return list(
            self.db.scalars(
                select(UserAddress)
                .where(UserAddress.user_id == user_id)
                .order_by(UserAddress.is_default.desc(), UserAddress.created_at.desc())
            ).all()
        )

    def get_address(self, user_id: uuid.UUID, address_id: uuid.UUID) -> Optional[UserAddress]:
        return self.db.scalar(
            select(UserAddress).where(
                UserAddress.id == address_id, UserAddress.user_id == user_id
            )
        )

    def clear_default_addresses(self, user_id: uuid.UUID) -> None:
        self.db.execute(
            update(UserAddress)
            .where(UserAddress.user_id == user_id)
            .values(is_default=False)
        )
