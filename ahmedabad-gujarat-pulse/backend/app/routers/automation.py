"""API endpoints for Automated News Sources, Fetch Jobs, Settings, and History."""

from typing import Optional
import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin, require_editor
from app.models.user import User
from app.schemas.automation import (
    AutomationSettingsUpdateRequest,
    NewsSourceCreateRequest,
    NewsSourceUpdateRequest,
    TriggerFetchRequest,
)
from app.services.news_automation_service import NewsAutomationService

router = APIRouter(prefix="/automation", tags=["Automated News System"])


@router.get("/overview")
def get_automation_overview(
    _: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).get_overview()


@router.get("/settings")
def get_automation_settings(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    svc = NewsAutomationService(db)
    return svc._serialize_settings(svc.get_or_create_settings())


@router.put("/settings")
@router.patch("/settings")
def update_automation_settings(
    payload: AutomationSettingsUpdateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).update_settings(payload)


@router.get("/sources")
def list_news_sources(
    _: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).list_sources()


@router.post("/sources", status_code=status.HTTP_201_CREATED)
def create_news_source(
    payload: NewsSourceCreateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).create_source(payload)


@router.put("/sources/{source_id}")
@router.patch("/sources/{source_id}")
def update_news_source(
    source_id: uuid.UUID,
    payload: NewsSourceUpdateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).update_source(source_id, payload)


@router.delete("/sources/{source_id}")
def delete_news_source(
    source_id: uuid.UUID,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).delete_source(source_id)


@router.post("/sources/{source_id}/test")
def test_news_source(
    source_id: uuid.UUID,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).test_source_connection(source_id)


@router.post("/fetch-now")
def trigger_manual_fetch(
    payload: TriggerFetchRequest = TriggerFetchRequest(),
    actor: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    src_uuid = uuid.UUID(payload.source_id) if payload.source_id else None
    return NewsAutomationService(db).run_fetch(
        source_id=src_uuid, trigger_type="manual", actor=actor
    )


@router.post("/deduplicate")
def deduplicate_articles(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).deduplicate_existing_articles()


@router.get("/jobs")
def list_fetch_jobs(
    limit: int = Query(default=25, ge=1, le=100),
    _: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).list_jobs(limit=limit)


@router.get("/imported")
def list_imported_articles(
    ingest_status: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=30, ge=1, le=100),
    _: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).list_imported(
        ingest_status=ingest_status, page=page, page_size=page_size
    )


@router.get("/articles")
def list_automation_bucket_articles(
    bucket: str = Query(
        default="all",
        pattern="^(all|automated|manual|pending|published|rejected|draft|scheduled)$",
    ),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    _: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).list_admin_bucket_articles(
        bucket=bucket, page=page, page_size=page_size
    )


@router.get("/articles/{article_id}/history")
def get_article_audit_history(
    article_id: uuid.UUID,
    _: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return NewsAutomationService(db).get_article_history(article_id)
