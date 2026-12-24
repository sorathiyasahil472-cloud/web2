"""Store uploaded image bytes permanently in PostgreSQL media table.

Revision ID: 0003_permanent_media_storage
Revises: 0002_automated_news_system
Create Date: 2026-12-24
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision: str = "0003_permanent_media_storage"
down_revision: Union[str, None] = "0002_automated_news_system"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    if inspector.has_table("media"):
        cols = {c["name"] for c in inspector.get_columns("media")}
        if "byte_size" not in cols:
            op.add_column("media", sa.Column("byte_size", sa.Integer(), nullable=True))
        if "binary_data" not in cols:
            op.add_column("media", sa.Column("binary_data", sa.LargeBinary(), nullable=True))


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    if inspector.has_table("media"):
        cols = {c["name"] for c in inspector.get_columns("media")}
        for col in ("binary_data", "byte_size"):
            if col in cols:
                op.drop_column("media", col)
