"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-05-17
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

processing_status = postgresql.ENUM(
    "uploaded",
    "queued",
    "processing",
    "completed",
    "quality_failed",
    "failed",
    name="processing_status",
)


def upgrade() -> None:
    processing_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "photos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("storage_key", sa.String(length=512), nullable=False, unique=True),
        sa.Column("status", processing_status, nullable=False, server_default="uploaded"),
        sa.Column("quality_report", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "outlines",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("photo_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("photos.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("status", processing_status, nullable=False, server_default="queued"),
        sa.Column("storage_key", sa.String(length=512), nullable=True, unique=True),
        sa.Column("points_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("version", sa.String(length=32), nullable=False, server_default="v1"),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_index("ix_photos_status", "photos", ["status"])
    op.create_index("ix_outlines_status", "outlines", ["status"])


def downgrade() -> None:
    op.drop_index("ix_outlines_status", table_name="outlines")
    op.drop_index("ix_photos_status", table_name="photos")
    op.drop_table("outlines")
    op.drop_table("photos")
    processing_status.drop(op.get_bind(), checkfirst=True)
