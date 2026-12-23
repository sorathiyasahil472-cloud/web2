"""Automated News Fetcher, Deduplication, Categorization, Publishing Mode & Audit Service."""

from calendar import timegm
from datetime import datetime, timedelta, timezone
from difflib import SequenceMatcher
import hashlib
import logging
import os
import re
from typing import Any, Dict, List, Optional, Set, Tuple
import uuid

import feedparser
from fastapi import HTTPException
import httpx
from sqlalchemy import desc, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import get_settings
from app.models.article import Article, ArticleTranslation
from app.models.automation import (
    AutomatedFetchJob,
    AutomationSetting,
    ImportedArticle,
    NewsApprovalHistory,
    NewsPublicationHistory,
    NewsSource,
    NewsSourceAttribution,
)
from app.models.category import Category
from app.models.location import Location
from app.models.user import User
from app.repositories.article_repo import ArticleRepository
from app.schemas.automation import (
    AutomationSettingsUpdateRequest,
    NewsSourceCreateRequest,
    NewsSourceUpdateRequest,
)
from app.services.ai_summary_service import generate_faithful_summary
from app.utils.pagination import build_pagination
from app.utils.serializers import serialize_article
from app.utils.url_safety import clean_html_text, validate_external_http_url

logger = logging.getLogger("ahmedabad_gujarat_pulse.automation")

# Keyword rules for automatic categorization & Gujarat city detection
CATEGORY_KEYWORDS: List[Tuple[str, Tuple[str, ...]]] = [
    ("ahmedabad", ("ahmedabad", "amc", "sabarmati", "sbr", "bopal", "sg highway", "kalupur", "manek chowk", "naroda", "amts", "brts")),
    ("ai-artificial-intelligence", ("artificial intelligence", "openai", "llm", "generative ai", "machine learning", "chatgpt", "deepmind", "neural", "ai model")),
    ("technology", ("technology", "semiconductor", "software", "cyber", "cloud", "5g", "telecom", "gadget", "smartphone", "it park", "data center", "tech")),
    ("startups", ("startup", "founder", "seed round", "series a", "venture capital", "incubator", "fintech", "accelerator", "unicorn", "funding")),
    ("business", ("economy", "stock", "sensex", "nifty", "rbi", "export", "port", "industry", "manufacturing", "market", "tariff", "trade", "business", "gst", "gift city")),
    ("local-business", ("msme", "local business", "textile", "diamond", "retail", "kirana", "artisan", "sme")),
    ("student-life", ("scholarship", "hostel", "campus", "placement", "fellowship", "intern", "student")),
    ("education", ("university", "school", "gseb", "cbse", "gtu", "iima", "nid", "ugc", "exam", "admission", "college", "education")),
    ("events", ("festival", "concert", "exhibition", "navratri", "workshop", "meetup", "literature fest", "book fair", "cultural", "show")),
    ("food-cafes", ("cafe", "restaurant", "coffee", "food", "culinary", "bakery", "street food", "dining")),
    ("politics", ("election", "parliament", "assembly", "mla", "mp", "minister", "cabinet", "bjp", "congress", "bill", "policy", "chief minister")),
    ("gujarat", ("gujarat", "surat", "vadodara", "rajkot", "gandhinagar", "bhavnagar", "anand", "jamnagar", "kutch", "dholera", "saurashtra")),
    ("india-news", ("india", "delhi", "mumbai", "supreme court", "union", "isro", "railway", "national", "pib")),
]

CITY_KEYWORDS: List[Tuple[str, Tuple[str, ...]]] = [
    ("Ahmedabad", ("ahmedabad", "amc", "sabarmati", "sg highway", "bopal", "navrangpura", "maninagar", "kalupur", "motera")),
    ("Gandhinagar", ("gandhinagar", "gift city", "ifsca", "sachivalaya", "kudasan", "infocity")),
    ("Surat", ("surat", "smc", "diamond bourse", "hazira", "adajan", "vesu")),
    ("Vadodara", ("vadodara", "baroda", "vmc", "alkapuri", "msu")),
    ("Rajkot", ("rajkot", "rmc", "saurashtra", "hirasar")),
    ("Bhavnagar", ("bhavnagar", "alang", "ghogha")),
    ("Anand", ("anand", "amul", "vallabh vidyanagar", "charotar")),
    ("Jamnagar", ("jamnagar", "reliance refinery", "khijadiya")),
]


_STOPWORDS = {
    "the", "and", "for", "with", "over", "into", "from", "says", "said",
    "after", "amid", "new", "more", "its", "are", "was", "has", "have",
    "that", "this", "will", "not", "but", "out", "about", "been",
}


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (value or "").lower().strip()).strip("-")
    return (slug[:240] or uuid.uuid4().hex[:8])


def normalize_headline(title: str) -> str:
    """Normalize headline across punctuation, quotes, and publisher suffixes."""
    cleaned = (title or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    cleaned = re.split(r"\s+[|\-–—]\s+(?:the hindu|indian express|economic times|times of india|pib|reuters|pti)\b", cleaned, maxsplit=1, flags=re.IGNORECASE)[0]
    return re.sub(r"[^a-z0-9]+", " ", cleaned.lower()).strip()


def canonicalize_url(url: str) -> str:
    cleaned = (url or "").split("?")[0].split("#")[0].rstrip("/").lower()
    cleaned = re.sub(r"^https?://(?:www\.|m\.)?", "", cleaned)
    return cleaned


def _significant_tokens(norm_title: str) -> Set[str]:
    return {w for w in norm_title.split() if len(w) >= 3 and w not in _STOPWORDS}


def is_similar_headline(norm_a: str, norm_b: str) -> bool:
    if not norm_a or not norm_b:
        return False
    if norm_a == norm_b:
        return True
    if SequenceMatcher(None, norm_a, norm_b).ratio() >= 0.80:
        return True
    tok_a = _significant_tokens(norm_a)
    tok_b = _significant_tokens(norm_b)
    if len(tok_a) >= 4 and len(tok_b) >= 4:
        overlap = len(tok_a & tok_b)
        union = len(tok_a | tok_b)
        smaller = min(len(tok_a), len(tok_b))
        if (overlap / union) >= 0.58 or (overlap / smaller) >= 0.72:
            return True
    return False


def compute_fingerprint(title: str, url: str = "") -> str:
    """Title-based SHA-256 fingerprint so identical headlines match across any source/URL."""
    norm_title = normalize_headline(title)
    if norm_title:
        return hashlib.sha256(norm_title.encode("utf-8")).hexdigest()
    return hashlib.sha256(canonicalize_url(url).encode("utf-8")).hexdigest()


class NewsAutomationService:
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.article_repo = ArticleRepository(db)

    # ------------------------------------------------------------------ #
    # Settings & Overview
    # ------------------------------------------------------------------ #
    def get_or_create_settings(self) -> AutomationSetting:
        cfg = self.db.scalar(
            select(AutomationSetting).where(AutomationSetting.key == "global")
        )
        if not cfg:
            now = datetime.now(timezone.utc)
            cfg = AutomationSetting(
                key="global",
                publishing_mode="manual_approval",
                global_fetch_interval_minutes=self.settings.DEFAULT_FETCH_INTERVAL_MINUTES,
                ai_summary_enabled=True,
                max_articles_per_fetch=15,
                next_run_at=now + timedelta(minutes=self.settings.DEFAULT_FETCH_INTERVAL_MINUTES),
            )
            self.db.add(cfg)
            self.db.commit()
            self.db.refresh(cfg)
        return cfg

    def update_settings(self, payload: AutomationSettingsUpdateRequest) -> dict:
        cfg = self.get_or_create_settings()
        data = payload.model_dump(exclude_unset=True)
        for k, v in data.items():
            setattr(cfg, k, v)
        if "global_fetch_interval_minutes" in data:
            cfg.next_run_at = datetime.now(timezone.utc) + timedelta(
                minutes=cfg.global_fetch_interval_minutes
            )
        self.db.commit()
        self.db.refresh(cfg)
        return self._serialize_settings(cfg)

    def get_overview(self) -> dict:
        cfg = self.get_or_create_settings()
        total_fetched = int(
            self.db.scalar(
                select(func.count(ImportedArticle.id)).where(
                    ImportedArticle.ingest_status.in_(("published", "pending_review", "draft"))
                )
            )
            or 0
        )
        total_published = int(
            self.db.scalar(
                select(func.count(Article.id)).where(Article.status == "Published")
            )
            or 0
        )
        pending_count = int(
            self.db.scalar(
                select(func.count(Article.id)).where(Article.status == "Pending Review")
            )
            or 0
        )
        rejected_count = int(
            self.db.scalar(
                select(func.count(Article.id)).where(Article.status == "Rejected")
            )
            or 0
        )
        duplicate_count = int(
            self.db.scalar(
                select(func.count(ImportedArticle.id)).where(
                    ImportedArticle.ingest_status == "duplicate"
                )
            )
            or 0
        )
        failed_jobs = int(
            self.db.scalar(
                select(func.count(AutomatedFetchJob.id)).where(
                    AutomatedFetchJob.status.in_(("failed", "partial_error"))
                )
            )
            or 0
        )
        manual_count = int(
            self.db.scalar(
                select(func.count(Article.id)).where(Article.is_automated.is_(False))
            )
            or 0
        )
        automated_count = int(
            self.db.scalar(
                select(func.count(Article.id)).where(Article.is_automated.is_(True))
            )
            or 0
        )
        last_success_job = self.db.scalar(
            select(AutomatedFetchJob)
            .where(AutomatedFetchJob.status == "completed")
            .order_by(desc(AutomatedFetchJob.finished_at))
            .limit(1)
        )
        active_sources = int(
            self.db.scalar(
                select(func.count(NewsSource.id)).where(NewsSource.is_enabled.is_(True))
            )
            or 0
        )
        return {
            "settings": self._serialize_settings(cfg),
            "activeSources": active_sources,
            "totalArticlesFetched": total_fetched,
            "totalAutomatedArticles": automated_count,
            "totalManualArticles": manual_count,
            "totalPublishedArticles": total_published,
            "pendingArticles": pending_count,
            "rejectedArticles": rejected_count,
            "duplicateArticles": duplicate_count,
            "failedFetchingJobs": failed_jobs,
            "lastSuccessfulFetchAt": (
                last_success_job.finished_at.isoformat()
                if last_success_job and last_success_job.finished_at
                else (cfg.last_run_at.isoformat() if cfg.last_run_at else None)
            ),
            "nextScheduledFetchAt": (
                cfg.next_run_at.isoformat() if cfg.next_run_at else None
            ),
        }

    # ------------------------------------------------------------------ #
    # News Sources CRUD + Connection Tester
    # ------------------------------------------------------------------ #
    def list_sources(self) -> List[dict]:
        rows = self.db.scalars(
            select(NewsSource)
            .options(
                selectinload(NewsSource.default_category),
                selectinload(NewsSource.default_location),
            )
            .order_by(NewsSource.name.asc())
        ).all()
        return [self._serialize_source(s) for s in rows]

    def create_source(self, payload: NewsSourceCreateRequest) -> dict:
        existing = self.db.scalar(
            select(NewsSource).where(func.lower(NewsSource.name) == payload.name.strip().lower())
        )
        if existing:
            raise HTTPException(status_code=409, detail="News source with this name already exists.")
        src = NewsSource(
            name=payload.name.strip(),
            source_type=payload.source_type,
            feed_url=payload.feed_url.strip(),
            api_key_env_var=(payload.api_key_env_var or "").strip() or None,
            default_category_id=(
                uuid.UUID(payload.default_category_id)
                if payload.default_category_id
                else None
            ),
            default_location_id=(
                uuid.UUID(payload.default_location_id)
                if payload.default_location_id
                else None
            ),
            fetch_interval_minutes=payload.fetch_interval_minutes,
            is_enabled=payload.is_enabled,
            is_trusted_auto_publish=payload.is_trusted_auto_publish,
            attribution_label=(payload.attribution_label or "").strip() or payload.name.strip(),
        )
        self.db.add(src)
        self.db.commit()
        return self._get_serialized_source(src.id)

    def update_source(self, source_id: uuid.UUID, payload: NewsSourceUpdateRequest) -> dict:
        src = self.db.get(NewsSource, source_id)
        if not src:
            raise HTTPException(status_code=404, detail="News source not found.")
        data = payload.model_dump(exclude_unset=True)
        for fk in ("default_category_id", "default_location_id"):
            if fk in data:
                val = data.pop(fk)
                setattr(src, fk, uuid.UUID(val) if val else None)
        for k, v in data.items():
            setattr(src, k, v)
        self.db.commit()
        return self._get_serialized_source(src.id)

    def delete_source(self, source_id: uuid.UUID) -> dict:
        src = self.db.get(NewsSource, source_id)
        if not src:
            raise HTTPException(status_code=404, detail="News source not found.")
        self.db.delete(src)
        self.db.commit()
        return {"ok": True, "deleted": str(source_id)}

    def test_source_connection(self, source_id: uuid.UUID) -> dict:
        src = self.db.get(NewsSource, source_id)
        if not src:
            raise HTTPException(status_code=404, detail="News source not found.")
        try:
            items = self._fetch_feed_items(src, max_items=5)
            src.last_status = "ok"
            src.last_error = None
            src.last_success_at = datetime.now(timezone.utc)
            self.db.commit()
            return {
                "ok": True,
                "source": src.name,
                "itemsDetected": len(items),
                "sampleTitles": [it["title"] for it in items[:3]],
            }
        except Exception as exc:
            src.last_status = "error"
            src.last_error = str(exc)[:500]
            self.db.commit()
            return {"ok": False, "source": src.name, "error": str(exc)}

    # ------------------------------------------------------------------ #
    # Fetch Pipeline & Scheduling
    # ------------------------------------------------------------------ #
    def run_fetch(
        self,
        *,
        source_id: Optional[uuid.UUID] = None,
        trigger_type: str = "manual",
        actor: Optional[User] = None,
    ) -> dict:
        cfg = self.get_or_create_settings()
        started_at = datetime.now(timezone.utc)

        if source_id:
            sources = [s for s in [self.db.get(NewsSource, source_id)] if s is not None]
            if not sources:
                raise HTTPException(status_code=404, detail="News source not found.")
        else:
            stmt = select(NewsSource).where(NewsSource.is_enabled.is_(True))
            sources = list(self.db.scalars(stmt).all())

        system_author = actor or self._get_editorial_system_user()
        categories = list(self.db.scalars(select(Category).where(Category.is_active.is_(True))).all())
        locations = list(self.db.scalars(select(Location)).all())

        # Load recent existing titles & canonical URLs/fingerprints for zero-duplicate enforcement
        recent_articles = self.db.execute(
            select(Article.id, Article.title, Article.source_url, Article.fingerprint)
            .order_by(desc(Article.created_at))
            .limit(400)
        ).all()
        seen_fingerprints: Set[str] = {r.fingerprint for r in recent_articles if r.fingerprint}
        seen_urls: Set[str] = {canonicalize_url(r.source_url) for r in recent_articles if r.source_url}
        seen_norm_titles: List[Tuple[uuid.UUID, str]] = [
            (r.id, normalize_headline(r.title)) for r in recent_articles if r.title
        ]
        for r in recent_articles:
            if r.title:
                seen_fingerprints.add(compute_fingerprint(r.title, r.source_url or ""))

        imported_rows = self.db.execute(
            select(ImportedArticle.fingerprint, ImportedArticle.original_url, ImportedArticle.raw_title)
            .where(
                ImportedArticle.ingest_status.in_(("published", "pending_review", "draft", "rejected"))
            )
            .order_by(desc(ImportedArticle.fetched_at))
            .limit(500)
        ).all()
        for ir in imported_rows:
            if ir.fingerprint:
                seen_fingerprints.add(ir.fingerprint)
            if ir.original_url:
                seen_urls.add(canonicalize_url(ir.original_url))
            if ir.raw_title:
                seen_fingerprints.add(compute_fingerprint(ir.raw_title, ir.original_url or ""))
                seen_norm_titles.append((uuid.UUID(int=0), normalize_headline(ir.raw_title)))

        job = AutomatedFetchJob(
            source_id=source_id,
            trigger_type=trigger_type,
            status="running",
            started_at=started_at,
        )
        self.db.add(job)
        self.db.flush()

        totals = {
            "found": 0,
            "saved": 0,
            "published": 0,
            "pending": 0,
            "duplicate": 0,
            "failed": 0,
        }
        source_logs: List[dict] = []
        any_source_error = False

        for src in sources:
            if not system_author:
                any_source_error = True
                source_logs.append({"source": src.name, "error": "No Admin/Editor user in database."})
                continue

            if cfg.publishing_mode == "manual_only" and trigger_type == "scheduled":
                source_logs.append(
                    {"source": src.name, "skipped": "Mode C (manual_only) pauses automatic scheduled imports."}
                )
                continue

            try:
                raw_items = self._fetch_feed_items(src, max_items=cfg.max_articles_per_fetch)
                src.last_fetched_at = datetime.now(timezone.utc)
                src.last_success_at = src.last_fetched_at
                src.last_status = "ok"
                src.last_error = None
                src_saved = 0

                for item in raw_items:
                    totals["found"] += 1
                    try:
                        outcome = self._process_single_item(
                            item=item,
                            src=src,
                            cfg=cfg,
                            job=job,
                            author=system_author,
                            categories=categories,
                            locations=locations,
                            seen_fingerprints=seen_fingerprints,
                            seen_urls=seen_urls,
                            seen_norm_titles=seen_norm_titles,
                        )
                        if outcome == "duplicate":
                            totals["duplicate"] += 1
                        elif outcome == "published":
                            totals["saved"] += 1
                            totals["published"] += 1
                            src_saved += 1
                        elif outcome in ("pending_review", "draft"):
                            totals["saved"] += 1
                            totals["pending"] += 1
                            src_saved += 1
                    except Exception as item_exc:
                        totals["failed"] += 1
                        logger.warning("Failed processing item from %s: %s", src.name, item_exc)
                        self.db.add(
                            ImportedArticle(
                                source_id=src.id,
                                job_id=job.id,
                                external_identifier=item.get("external_id"),
                                original_url=(item.get("url") or src.feed_url)[:768],
                                source_name=src.name,
                                raw_title=(item.get("title") or "Untitled")[:360],
                                raw_summary=(item.get("summary") or "")[:1000],
                                fingerprint=compute_fingerprint(
                                    item.get("title", ""), item.get("url", "")
                                ),
                                ingest_status="failed",
                                publishing_mode=cfg.publishing_mode,
                                fetched_at=datetime.now(timezone.utc),
                                error_detail=str(item_exc)[:500],
                            )
                        )
                src.articles_fetched_count += src_saved
                source_logs.append(
                    {"source": src.name, "status": "ok", "found": len(raw_items), "saved": src_saved}
                )
            except Exception as src_exc:
                any_source_error = True
                totals["failed"] += 1
                src.last_fetched_at = datetime.now(timezone.utc)
                src.last_status = "error"
                src.last_error = str(src_exc)[:500]
                source_logs.append({"source": src.name, "status": "error", "error": str(src_exc)})
                logger.warning("Source fetch failed (%s): %s", src.name, src_exc)

        finished_at = datetime.now(timezone.utc)
        job.finished_at = finished_at
        job.items_found = totals["found"]
        job.items_saved = totals["saved"]
        job.items_published = totals["published"]
        job.items_pending = totals["pending"]
        job.items_duplicate = totals["duplicate"]
        job.items_failed = totals["failed"]
        if any_source_error and totals["saved"] == 0 and len(sources) > 0:
            job.status = "failed"
        elif any_source_error or totals["failed"] > 0:
            job.status = "partial_error"
        else:
            job.status = "completed"
        job.log_details = {"sources": source_logs}

        cfg.last_run_at = finished_at
        cfg.next_run_at = finished_at + timedelta(minutes=cfg.global_fetch_interval_minutes)

        self.db.commit()
        self.db.refresh(job)
        return self._serialize_job(job)

    def publish_due_scheduled_articles(self) -> int:
        """Promote Scheduled articles whose scheduled_for <= now to Published."""
        now = datetime.now(timezone.utc)
        due = list(
            self.db.scalars(
                select(Article).where(
                    Article.status == "Scheduled",
                    Article.scheduled_for.is_not(None),
                    Article.scheduled_for <= now,
                )
            ).all()
        )
        for art in due:
            art.status = "Published"
            art.published_at = art.published_at or now
            self.db.add(
                NewsApprovalHistory(
                    article_id=art.id,
                    actor_id=art.author_id,
                    previous_status="Scheduled",
                    new_status="Published",
                    action="scheduled_published",
                    note="Automatically published on scheduled time",
                )
            )
            self.db.add(
                NewsPublicationHistory(
                    article_id=art.id,
                    published_by_id=art.author_id,
                    publishing_mode=art.publishing_mode or "manual",
                    channel="automated" if art.is_automated else "manual",
                    source_name=art.source_name or "Ahmedabad & Gujarat Pulse",
                    published_at=now,
                )
            )
        if due:
            self.db.commit()
        return len(due)

    # ------------------------------------------------------------------ #
    # Admin Listings & History
    # ------------------------------------------------------------------ #
    def list_jobs(self, limit: int = 25) -> List[dict]:
        rows = self.db.scalars(
            select(AutomatedFetchJob)
            .options(selectinload(AutomatedFetchJob.source))
            .order_by(desc(AutomatedFetchJob.started_at))
            .limit(limit)
        ).all()
        return [self._serialize_job(j) for j in rows]

    def list_imported(
        self, ingest_status: Optional[str] = None, page: int = 1, page_size: int = 30
    ) -> dict:
        stmt = (
            select(ImportedArticle)
            .options(selectinload(ImportedArticle.source))
            .order_by(desc(ImportedArticle.fetched_at))
        )
        if ingest_status:
            stmt = stmt.where(ImportedArticle.ingest_status == ingest_status)
        total = int(self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0)
        items = list(
            self.db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all()
        )
        serialized = [
            {
                "id": str(it.id),
                "sourceId": str(it.source_id),
                "sourceName": it.source_name,
                "articleId": str(it.article_id) if it.article_id else None,
                "originalUrl": it.original_url,
                "rawTitle": it.raw_title,
                "rawSummary": it.raw_summary,
                "detectedCategory": it.detected_category or "",
                "detectedCity": it.detected_city or "",
                "fingerprint": it.fingerprint,
                "ingestStatus": it.ingest_status,
                "publishingMode": it.publishing_mode,
                "fetchedAt": it.fetched_at.isoformat() if it.fetched_at else None,
                "sourcePublishedAt": (
                    it.source_published_at.isoformat() if it.source_published_at else None
                ),
                "errorDetail": it.error_detail or "",
            }
            for it in items
        ]
        return build_pagination(serialized, total, page, page_size)

    def list_admin_bucket_articles(
        self, bucket: str = "all", page: int = 1, page_size: int = 50
    ) -> dict:
        status_filter = None
        is_automated = None
        if bucket == "automated":
            is_automated = True
        elif bucket == "manual":
            is_automated = False
        elif bucket == "pending":
            status_filter = "Pending Review"
        elif bucket == "published":
            status_filter = "Published"
        elif bucket == "rejected":
            status_filter = "Rejected"
        elif bucket == "draft":
            status_filter = "Draft"
        elif bucket == "scheduled":
            status_filter = "Scheduled"

        return build_pagination(
            *self._search_and_serialize(
                status_filter=status_filter,
                is_automated=is_automated,
                page=page,
                page_size=page_size,
            ),
            page,
            page_size,
        )

    def get_article_history(self, article_id: uuid.UUID) -> dict:
        art = self.db.scalar(
            select(Article)
            .options(
                selectinload(Article.approval_history),
                selectinload(Article.publication_history),
                selectinload(Article.attribution),
            )
            .where(Article.id == article_id)
        )
        if not art:
            raise HTTPException(status_code=404, detail="Article not found.")
        return {
            "articleId": str(art.id),
            "title": art.title,
            "approvalHistory": [
                {
                    "id": str(h.id),
                    "previousStatus": h.previous_status,
                    "newStatus": h.new_status,
                    "action": h.action,
                    "note": h.note or "",
                    "createdAt": h.created_at.isoformat() if h.created_at else None,
                }
                for h in art.approval_history
            ],
            "publicationHistory": [
                {
                    "id": str(p.id),
                    "publishingMode": p.publishing_mode,
                    "channel": p.channel,
                    "sourceName": p.source_name or "",
                    "publishedAt": p.published_at.isoformat() if p.published_at else None,
                }
                for p in art.publication_history
            ],
            "attribution": (
                {
                    "sourceName": art.attribution.source_name,
                    "originalArticleUrl": art.attribution.original_article_url,
                    "attributionText": art.attribution.attribution_text,
                    "fetchedAt": (
                        art.attribution.fetched_at.isoformat()
                        if art.attribution.fetched_at
                        else None
                    ),
                }
                if art.attribution
                else None
            ),
        }

    # ------------------------------------------------------------------ #
    # Internal Helpers
    # ------------------------------------------------------------------ #
    def _search_and_serialize(self, *, status_filter, is_automated, page, page_size):
        items, total = self.article_repo.search_articles(
            status_filter=status_filter,
            is_automated=is_automated,
            page=page,
            page_size=page_size,
        )
        return [serialize_article(a) for a in items], total

    def _fetch_feed_items(self, src: NewsSource, max_items: int = 15) -> List[dict]:
        url = validate_external_http_url(src.feed_url)
        headers = {
            "User-Agent": "AhmedabadGujaratPulseBot/1.0 (+https://ahmedabad-gujarat-pulse-web.onrender.com)"
        }
        if src.source_type == "api" and src.api_key_env_var:
            secret_val = os.getenv(src.api_key_env_var, "")
            if secret_val:
                headers["X-Api-Key"] = secret_val

        last_exc: Optional[Exception] = None
        resp: Optional[httpx.Response] = None
        for attempt in range(2):
            try:
                resp = httpx.get(url, headers=headers, timeout=15.0, follow_redirects=True)
                resp.raise_for_status()
                break
            except Exception as exc:
                last_exc = exc
        if resp is None:
            raise last_exc or RuntimeError("Failed to reach source feed.")

        if src.source_type == "api":
            data = resp.json()
            raw_list = (
                data.get("articles")
                or data.get("results")
                or data.get("items")
                or (data if isinstance(data, list) else [])
            )
            results = []
            for entry in raw_list[:max_items]:
                if not isinstance(entry, dict):
                    continue
                results.append(
                    {
                        "title": clean_html_text(entry.get("title") or ""),
                        "summary": clean_html_text(
                            entry.get("description") or entry.get("summary") or ""
                        ),
                        "url": (entry.get("url") or entry.get("link") or "").strip(),
                        "external_id": str(entry.get("id") or entry.get("url") or ""),
                        "published_at": self._parse_date(
                            entry.get("publishedAt") or entry.get("pubDate")
                        ),
                        "image": entry.get("urlToImage") or entry.get("image") or "",
                        "author": entry.get("author") or src.name,
                    }
                )
            return [r for r in results if r["title"] and r["url"]]

        # RSS / Atom parsing via feedparser
        parsed = feedparser.parse(resp.content)
        results = []
        for entry in (parsed.entries or [])[:max_items]:
            title = clean_html_text(getattr(entry, "title", "") or "")
            link = (getattr(entry, "link", "") or "").strip()
            raw_desc = (
                getattr(entry, "summary", "")
                or getattr(entry, "description", "")
                or ""
            )
            pub_dt = None
            if getattr(entry, "published_parsed", None):
                pub_dt = datetime.fromtimestamp(
                    timegm(entry.published_parsed), tz=timezone.utc
                )
            elif getattr(entry, "updated_parsed", None):
                pub_dt = datetime.fromtimestamp(
                    timegm(entry.updated_parsed), tz=timezone.utc
                )

            image_url = ""
            media_content = getattr(entry, "media_content", None) or []
            if media_content and isinstance(media_content, list):
                image_url = media_content[0].get("url", "") or ""
            if not image_url:
                enclosures = getattr(entry, "enclosures", None) or []
                if enclosures:
                    image_url = enclosures[0].get("href", "") or ""

            if title and link:
                results.append(
                    {
                        "title": title[:280],
                        "summary": clean_html_text(raw_desc),
                        "url": link[:768],
                        "external_id": str(getattr(entry, "id", "") or link)[:512],
                        "published_at": pub_dt,
                        "image": image_url[:512],
                        "author": clean_html_text(getattr(entry, "author", "") or src.name)[:140],
                    }
                )
        return results

    def deduplicate_existing_articles(self) -> dict:
        """Scan existing articles and remove redundant exact or near-duplicate copies cleanly."""
        rows = list(
            self.db.scalars(
                select(Article).order_by(
                    Article.is_automated.asc(),  # Keep manual articles first
                    desc(Article.status == "Published"),  # Prefer Published
                    Article.created_at.asc(),
                )
            ).all()
        )
        kept: List[Tuple[uuid.UUID, str]] = []
        kept_fps: Set[str] = set()
        kept_urls: Set[str] = set()
        removed_titles: List[str] = []

        for art in rows:
            norm_title = normalize_headline(art.title)
            fp = compute_fingerprint(art.title, art.source_url or "")
            canon_url = canonicalize_url(art.source_url or "")

            is_dup = False
            matched_id: Optional[uuid.UUID] = None
            if fp in kept_fps or (canon_url and canon_url in kept_urls):
                is_dup = True
            else:
                for kid, k_title in kept:
                    if is_similar_headline(norm_title, k_title):
                        is_dup = True
                        matched_id = kid
                        break

            if is_dup and art.is_automated:
                removed_titles.append(art.title)
                imp_rows = list(
                    self.db.scalars(
                        select(ImportedArticle).where(ImportedArticle.article_id == art.id)
                    ).all()
                )
                for ir in imp_rows:
                    ir.ingest_status = "duplicate"
                    ir.article_id = matched_id
                self.db.delete(art)
            else:
                if not art.fingerprint:
                    art.fingerprint = fp
                kept.append((art.id, norm_title))
                kept_fps.add(fp)
                if canon_url:
                    kept_urls.add(canon_url)

        self.db.commit()
        return {"ok": True, "removedCount": len(removed_titles), "removedTitles": removed_titles}

    def _process_single_item(
        self,
        *,
        item: dict,
        src: NewsSource,
        cfg: AutomationSetting,
        job: AutomatedFetchJob,
        author: User,
        categories: List[Category],
        locations: List[Location],
        seen_fingerprints: Optional[Set[str]] = None,
        seen_urls: Optional[Set[str]] = None,
        seen_norm_titles: Optional[List[Tuple[uuid.UUID, str]]] = None,
    ) -> str:
        title = item["title"].strip()
        url = validate_external_http_url(item["url"])
        norm_title = normalize_headline(title)
        canon_url = canonicalize_url(url)
        fingerprint = compute_fingerprint(title, url)
        now = datetime.now(timezone.utc)

        matched_article_id: Optional[uuid.UUID] = None
        is_duplicate = False

        if seen_fingerprints is not None and fingerprint in seen_fingerprints:
            is_duplicate = True
        elif seen_urls is not None and canon_url in seen_urls:
            is_duplicate = True
        elif seen_norm_titles is not None:
            for existing_id, existing_norm in seen_norm_titles:
                if is_similar_headline(norm_title, existing_norm):
                    is_duplicate = True
                    if existing_id.int != 0:
                        matched_article_id = existing_id
                    break

        if not is_duplicate:
            dup_article = self.db.scalar(
                select(Article.id).where(
                    or_(Article.fingerprint == fingerprint, Article.source_url == url)
                )
            )
            if dup_article:
                is_duplicate = True
                matched_article_id = dup_article

        if is_duplicate:
            self.db.add(
                ImportedArticle(
                    source_id=src.id,
                    job_id=job.id,
                    article_id=matched_article_id,
                    external_identifier=item.get("external_id"),
                    original_url=url,
                    source_name=src.attribution_label or src.name,
                    raw_title=title[:360],
                    raw_summary=(item.get("summary") or "")[:1000],
                    fingerprint=fingerprint,
                    ingest_status="duplicate",
                    publishing_mode=cfg.publishing_mode,
                    source_published_at=item.get("published_at"),
                    fetched_at=now,
                )
            )
            return "duplicate"

        cat = self._detect_category(title, item.get("summary", ""), src, categories)
        loc = self._detect_location(title, item.get("summary", ""), src, locations)

        lead_summary, paragraphs = generate_faithful_summary(
            title=title,
            raw_summary=item.get("summary", ""),
            source_name=src.attribution_label or src.name,
            enabled=cfg.ai_summary_enabled,
        )

        # Publishing Mode Decision:
        # Mode A (automatic): Publish only if source is trusted & valid
        # Mode B (manual_approval): Default -> Pending Review
        # Mode C (manual_only): Save as Draft for manual admin action
        if cfg.publishing_mode == "automatic" and src.is_trusted_auto_publish:
            art_status = "Published"
            ingest_status = "published"
            published_at = item.get("published_at") or now
            action_name = "auto_published"
        elif cfg.publishing_mode == "manual_only":
            art_status = "Draft"
            ingest_status = "draft"
            published_at = None
            action_name = "draft_saved"
        else:
            art_status = "Pending Review"
            ingest_status = "pending_review"
            published_at = None
            action_name = "fetched_pending"

        slug = _slugify(title)
        if self.article_repo.get_by_identifier(slug):
            slug = f"{slug}-{uuid.uuid4().hex[:6]}"

        article = Article(
            title=title[:280],
            slug=slug,
            short_description=lead_summary,
            content="\n\n".join(paragraphs),
            featured_image=item.get("image") or "",
            sub_topic=cat.slug,
            reading_time=max(2, min(8, len(" ".join(paragraphs).split()) // 120 + 2)),
            author_role_label="Syndicated Wire",
            author_desk=f"{src.attribution_label or src.name} • {loc.city_name}",
            category_id=cat.id,
            location_id=loc.id,
            author_id=author.id,
            status=art_status,
            language="en",
            is_breaking=False,
            is_featured=False,
            published_at=published_at,
            is_automated=True,
            source_id=src.id,
            source_name=src.attribution_label or src.name,
            source_url=url,
            external_id=item.get("external_id"),
            fingerprint=fingerprint,
            publishing_mode=cfg.publishing_mode,
            fetched_at=now,
            manual_author_name=item.get("author") or src.name,
            seo_title=title[:280],
            seo_description=lead_summary[:300],
        )
        self.db.add(article)
        self.db.flush()

        if seen_fingerprints is not None:
            seen_fingerprints.add(fingerprint)
        if seen_urls is not None:
            seen_urls.add(canon_url)
        if seen_norm_titles is not None:
            seen_norm_titles.append((article.id, norm_title))

        self.db.add(
            ArticleTranslation(
                article_id=article.id,
                language_code="en",
                title=title[:320],
                short_description=lead_summary,
                content_paragraphs=paragraphs,
            )
        )
        self.db.add(
            ImportedArticle(
                source_id=src.id,
                job_id=job.id,
                article_id=article.id,
                external_identifier=item.get("external_id"),
                original_url=url,
                source_name=src.attribution_label or src.name,
                raw_title=title[:360],
                raw_summary=(item.get("summary") or "")[:1000],
                detected_category=cat.name,
                detected_city=loc.city_name,
                fingerprint=fingerprint,
                ingest_status=ingest_status,
                publishing_mode=cfg.publishing_mode,
                source_published_at=item.get("published_at"),
                fetched_at=now,
            )
        )
        self.db.add(
            NewsApprovalHistory(
                article_id=article.id,
                actor_id=author.id,
                previous_status=None,
                new_status=art_status,
                action=action_name,
                note=f"Fetched via {src.name} ({cfg.publishing_mode} mode)",
            )
        )
        self.db.add(
            NewsSourceAttribution(
                article_id=article.id,
                source_id=src.id,
                source_name=src.attribution_label or src.name,
                original_article_url=url,
                source_feed_url=src.feed_url,
                source_published_at=item.get("published_at"),
                fetched_at=now,
                attribution_text=f"Source: {src.attribution_label or src.name}",
            )
        )
        if art_status == "Published":
            self.db.add(
                NewsPublicationHistory(
                    article_id=article.id,
                    published_by_id=author.id,
                    publishing_mode=cfg.publishing_mode,
                    channel="automated",
                    source_name=src.attribution_label or src.name,
                    published_at=published_at or now,
                )
            )
        return ingest_status

    def _detect_category(
        self, title: str, summary: str, src: NewsSource, categories: List[Category]
    ) -> Category:
        text = f"{title} {summary}".lower()
        by_slug = {c.slug: c for c in categories}
        for slug, words in CATEGORY_KEYWORDS:
            if slug in by_slug and any(w in text for w in words):
                return by_slug[slug]
        if src.default_category_id:
            for c in categories:
                if c.id == src.default_category_id:
                    return c
        return by_slug.get("gujarat") or by_slug.get("ahmedabad") or categories[0]

    def _detect_location(
        self, title: str, summary: str, src: NewsSource, locations: List[Location]
    ) -> Location:
        text = f"{title} {summary}".lower()
        by_name = {loc.city_name.lower(): loc for loc in locations}
        for city_name, words in CITY_KEYWORDS:
            if city_name.lower() in by_name and any(w in text for w in words):
                return by_name[city_name.lower()]
        if src.default_location_id:
            for loc in locations:
                if loc.id == src.default_location_id:
                    return loc
        return by_name.get("ahmedabad") or by_name.get("gandhinagar") or locations[0]

    def _get_editorial_system_user(self) -> Optional[User]:
        return self.db.scalar(
            select(User).order_by(User.created_at.asc()).limit(1)
        )

    def _get_serialized_source(self, source_id: uuid.UUID) -> dict:
        src = self.db.scalar(
            select(NewsSource)
            .options(
                selectinload(NewsSource.default_category),
                selectinload(NewsSource.default_location),
            )
            .where(NewsSource.id == source_id)
        )
        return self._serialize_source(src)

    def _serialize_source(self, src: NewsSource) -> dict:
        return {
            "id": str(src.id),
            "name": src.name,
            "source_type": src.source_type,
            "feed_url": src.feed_url,
            "api_key_env_var": src.api_key_env_var or "",
            "default_category_id": str(src.default_category_id) if src.default_category_id else "",
            "default_category_name": src.default_category.name if src.default_category else "Auto-Detect",
            "default_location_id": str(src.default_location_id) if src.default_location_id else "",
            "default_location_name": src.default_location.city_name if src.default_location else "Auto-Detect",
            "fetch_interval_minutes": src.fetch_interval_minutes,
            "is_enabled": src.is_enabled,
            "is_trusted_auto_publish": src.is_trusted_auto_publish,
            "attribution_label": src.attribution_label or src.name,
            "last_fetched_at": src.last_fetched_at.isoformat() if src.last_fetched_at else None,
            "last_success_at": src.last_success_at.isoformat() if src.last_success_at else None,
            "last_status": src.last_status,
            "last_error": src.last_error or "",
            "articles_fetched_count": src.articles_fetched_count,
        }

    def _serialize_settings(self, cfg: AutomationSetting) -> dict:
        return {
            "publishing_mode": cfg.publishing_mode,
            "global_fetch_interval_minutes": cfg.global_fetch_interval_minutes,
            "ai_summary_enabled": cfg.ai_summary_enabled,
            "max_articles_per_fetch": cfg.max_articles_per_fetch,
            "last_run_at": cfg.last_run_at.isoformat() if cfg.last_run_at else None,
            "next_run_at": cfg.next_run_at.isoformat() if cfg.next_run_at else None,
        }

    def _serialize_job(self, job: AutomatedFetchJob) -> dict:
        return {
            "id": str(job.id),
            "source_id": str(job.source_id) if job.source_id else None,
            "source_name": job.source.name if job.source else "All Enabled Sources",
            "trigger_type": job.trigger_type,
            "status": job.status,
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "finished_at": job.finished_at.isoformat() if job.finished_at else None,
            "items_found": job.items_found,
            "items_saved": job.items_saved,
            "items_published": job.items_published,
            "items_pending": job.items_pending,
            "items_duplicate": job.items_duplicate,
            "items_failed": job.items_failed,
            "error_message": job.error_message or "",
            "log_details": job.log_details or {},
        }

    @staticmethod
    def _parse_date(raw: Optional[str]) -> Optional[datetime]:
        if not raw:
            return None
        try:
            return datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except Exception:
            return None
