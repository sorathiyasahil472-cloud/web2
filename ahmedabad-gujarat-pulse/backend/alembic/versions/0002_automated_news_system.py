"""Add Automated News Management tables and hybrid Article columns.

Revision ID: 0002_automated_news_system
Revises: 0001_initial_schema
Create Date: 2026-12-24
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

from app.core.database import Base
import app.models  # noqa: F401

revision: str = "0002_automated_news_system"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    # Create any newly introduced tables cleanly without dropping existing data
    Base.metadata.create_all(bind=bind, checkfirst=True)

    # Ensure existing `articles` table receives new hybrid automated/manual columns
    inspector = inspect(bind)
    if inspector.has_table("articles"):
        existing_cols = {c["name"] for c in inspector.get_columns("articles")}
        existing_indexes = {idx["name"] for idx in inspector.get_indexes("articles")}

        if "is_automated" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column(
                    "is_automated",
                    sa.Boolean(),
                    nullable=False,
                    server_default=sa.text("false"),
                ),
            )
        if "source_id" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column(
                    "source_id",
                    sa.UUID(),
                    sa.ForeignKey("news_sources.id", ondelete="SET NULL"),
                    nullable=True,
                ),
            )
        if "source_name" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column("source_name", sa.String(length=160), nullable=True),
            )
        if "source_url" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column("source_url", sa.String(length=768), nullable=True),
            )
        if "external_id" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column("external_id", sa.String(length=512), nullable=True),
            )
        if "fingerprint" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column("fingerprint", sa.String(length=64), nullable=True),
            )
        if "publishing_mode" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column(
                    "publishing_mode",
                    sa.String(length=32),
                    nullable=False,
                    server_default=sa.text("'manual'"),
                ),
            )
        if "fetched_at" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=True),
            )
        if "manual_author_name" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column("manual_author_name", sa.String(length=140), nullable=True),
            )
        if "seo_title" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column("seo_title", sa.String(length=320), nullable=True),
            )
        if "seo_description" not in existing_cols:
            op.add_column(
                "articles",
                sa.Column("seo_description", sa.Text(), nullable=True),
            )

        if "ix_pulse_articles_fingerprint" not in existing_indexes:
            op.create_index("ix_pulse_articles_fingerprint", "articles", ["fingerprint"])
        if "ix_pulse_articles_is_automated" not in existing_indexes:
            op.create_index("ix_pulse_articles_is_automated", "articles", ["is_automated"])


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    if inspector.has_table("articles"):
        existing_cols = {c["name"] for c in inspector.get_columns("articles")}
        existing_indexes = {idx["name"] for idx in inspector.get_indexes("articles")}
        for idx in ("ix_pulse_articles_is_automated", "ix_pulse_articles_fingerprint"):
            if idx in existing_indexes:
                op.drop_index(idx, table_name="articles")
        for col in (
            "seo_description",
            "seo_title",
            "manual_author_name",
            "fetched_at",
            "publishing_mode",
            "fingerprint",
            "external_id",
            "source_url",
            "source_name",
            "source_id",
            "is_automated",
        ):
            if col in existing_cols:
                op.drop_column("articles", col)

    for tbl in (
        "news_source_attributions",
        "news_publication_history",
        "news_approval_history",
        "imported_articles",
        "automated_fetch_jobs",
        "automation_settings",
        "news_sources",
    ):
        if inspector.has_table(tbl):
            op.drop_table(tbl)
