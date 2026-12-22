from typing import Optional
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin, require_editor, require_super_admin
from app.models.user import User
from app.schemas.admin import AdminUserUpdateRequest, EditorialDecisionRequest
from app.services.admin_analytics_service import AdminAnalyticsService
from app.services.article_service import ArticleService

router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])


@router.get("/stats")
def get_admin_stats(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminAnalyticsService(db).get_dashboard_stats()


@router.get("/articles")
def list_all_articles_for_admin(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    _: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(
        status_filter=status_filter, page=page, page_size=page_size
    )


@router.post("/articles/{identifier}/approve")
def approve_article(
    identifier: str,
    payload: EditorialDecisionRequest = EditorialDecisionRequest(),
    actor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return ArticleService(db).transition_status(
        actor, identifier, "Published", note=payload.note or "Approved & published"
    )


@router.post("/articles/{identifier}/reject")
def reject_article(
    identifier: str,
    payload: EditorialDecisionRequest = EditorialDecisionRequest(),
    actor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return ArticleService(db).transition_status(
        actor, identifier, "Rejected", note=payload.note or "Needs revision"
    )


@router.get("/users")
def list_users(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminAnalyticsService(db).list_users(skip=skip, limit=limit)


@router.patch("/users/{user_id}")
def update_user_account(
    user_id: uuid.UUID,
    payload: AdminUserUpdateRequest,
    actor: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    actor_role = actor.role.role_name if actor.role else ""
    if payload.role_name in ("Super Admin", "Admin") and actor_role != "Super Admin":
        # Only Super Admin can manage Admin/Super Admin roles
        _ = require_super_admin(actor)
    return AdminAnalyticsService(db).update_user(user_id, payload)
