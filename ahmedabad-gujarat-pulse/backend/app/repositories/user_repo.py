from typing import List, Optional
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.notification import Notification
from app.models.role import Role
from app.models.user import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_role(self, role_name: str) -> Optional[Role]:
        return self.db.scalar(select(Role).where(Role.role_name == role_name))

    def ensure_role(self, role_name: str, description: str = "") -> Role:
        role = self.get_role(role_name)
        if not role:
            role = Role(role_name=role_name, description=description)
            self.db.add(role)
            self.db.flush()
        return role

    def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        return self.db.scalar(
            select(User).options(selectinload(User.role)).where(User.id == user_id)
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

    def list_notifications(self, user_id: uuid.UUID) -> List[Notification]:
        return list(
            self.db.scalars(
                select(Notification)
                .where(Notification.user_id == user_id)
                .order_by(Notification.created_at.desc())
                .limit(40)
            ).all()
        )
