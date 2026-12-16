"""add draft generation jobs

Revision ID: 9f3b1c2d4e5a
Revises: 8c89f2444587
Create Date: 2026-12-16 21:00:00.000000+00:00

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "9f3b1c2d4e5a"
down_revision: Union[str, None] = "8c89f2444587"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "draft_generation_jobs",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("project_id", sa.UUID(), nullable=False),
        sa.Column("topic", sa.Text(), nullable=False),
        sa.Column("academic_level", sa.String(), nullable=False),
        sa.Column("language", sa.String(), nullable=False),
        sa.Column("citation_style", sa.String(), nullable=False),
        sa.Column("output_type", sa.String(), nullable=False),
        sa.Column("paper_ids", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("status_message", sa.String(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("pdf_object_key", sa.String(), nullable=True),
        sa.Column("pdf_url", sa.String(), nullable=True),
        sa.Column("docx_object_key", sa.String(), nullable=True),
        sa.Column("docx_url", sa.String(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.ForeignKeyConstraint(["project_id"], ["project.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_draft_generation_jobs_project_created",
        "draft_generation_jobs",
        ["project_id", "created_at"],
        unique=False,
    )
    op.create_index(
        op.f("ix_draft_generation_jobs_project_id"),
        "draft_generation_jobs",
        ["project_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_draft_generation_jobs_user_id"),
        "draft_generation_jobs",
        ["user_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_draft_generation_jobs_user_id"),
        table_name="draft_generation_jobs",
    )
    op.drop_index(
        op.f("ix_draft_generation_jobs_project_id"),
        table_name="draft_generation_jobs",
    )
    op.drop_index(
        "ix_draft_generation_jobs_project_created",
        table_name="draft_generation_jobs",
    )
    op.drop_table("draft_generation_jobs")
