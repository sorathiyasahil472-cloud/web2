"""Background APScheduler service for automated news fetching and scheduled publication."""

from datetime import datetime, timezone
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.services.news_automation_service import NewsAutomationService

logger = logging.getLogger("ahmedabad_gujarat_pulse.scheduler")
_scheduler: AsyncIOScheduler | None = None


def _run_scheduled_tick() -> None:
    """Periodic tick: promote due Scheduled articles and run automated news fetch if due."""
    with SessionLocal() as db:
        try:
            svc = NewsAutomationService(db)
            promoted = svc.publish_due_scheduled_articles()
            if promoted:
                logger.info("Promoted %d due scheduled article(s) to Published.", promoted)

            cfg = svc.get_or_create_settings()
            now = datetime.now(timezone.utc)
            if cfg.publishing_mode == "manual_only":
                return
            if cfg.next_run_at is None or cfg.next_run_at <= now:
                job = svc.run_fetch(trigger_type="scheduled")
                logger.info(
                    "Scheduled fetch completed: status=%s saved=%s dup=%s",
                    job["status"],
                    job["items_saved"],
                    job["items_duplicate"],
                )
        except Exception as exc:
            logger.exception("Scheduled news automation tick failed cleanly: %s", exc)


def _run_daily_maintenance() -> None:
    """Daily refresh sweep ensuring all scheduled items and active sources run at least once daily."""
    with SessionLocal() as db:
        try:
            svc = NewsAutomationService(db)
            svc.publish_due_scheduled_articles()
            cfg = svc.get_or_create_settings()
            if cfg.publishing_mode != "manual_only":
                svc.run_fetch(trigger_type="scheduled")
        except Exception as exc:
            logger.exception("Daily news maintenance job error: %s", exc)


def start_news_scheduler() -> None:
    global _scheduler
    settings = get_settings()
    if not settings.ENABLE_NEWS_SCHEDULER or settings.APP_ENV == "test":
        logger.info("News scheduler disabled in current environment (%s).", settings.APP_ENV)
        return
    if _scheduler and _scheduler.running:
        return

    _scheduler = AsyncIOScheduler(timezone="UTC")
    interval_secs = max(60, int(settings.SCHEDULER_TICK_SECONDS))
    _scheduler.add_job(
        _run_scheduled_tick,
        trigger="interval",
        seconds=interval_secs,
        id="pulse_news_fetch_tick",
        replace_existing=True,
        max_instances=1,
    )
    _scheduler.add_job(
        _run_daily_maintenance,
        trigger="cron",
        hour=1,
        minute=30,
        id="pulse_daily_news_refresh",
        replace_existing=True,
        max_instances=1,
    )
    _scheduler.start()
    logger.info("Automated News APScheduler started (tick every %ss).", interval_secs)


def stop_news_scheduler() -> None:
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Automated News APScheduler stopped.")
    _scheduler = None
