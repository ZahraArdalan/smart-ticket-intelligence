
"""create initial tickets table

Revision ID: a1b2c3d4e5f6
Revises:
"""

from alembic import op
import sqlalchemy as sa


revision = "a1b2c3d4e5f6"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tickets",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(always=True),
            nullable=False
        ),
        sa.Column("subject", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("priority", sa.String(20), nullable=False),
        sa.Column("user_priority", sa.String(20), nullable=False),
        sa.Column(
            "ai_predicted_priority",
            sa.String(20),
            nullable=False
        ),
        sa.Column("category", sa.String(50), nullable=True),
        sa.Column(
            "status",
            sa.String(20),
            server_default=sa.text("'Open'"),
            nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),
        sa.CheckConstraint(
            "priority IN ('Low', 'Medium', 'High', 'Critical')",
            name="check_ticket_priority"
        ),
        sa.CheckConstraint(
            "user_priority IN ('Low', 'Medium', 'High', 'Critical')",
            name="check_user_priority"
        ),
        sa.CheckConstraint(
            "ai_predicted_priority IN ('Low', 'Medium', 'High', 'Critical')",
            name="check_ai_predicted_priority"
        ),
        sa.CheckConstraint(
            "status IN ('Open', 'In Progress', 'Resolved', 'Closed')",
            name="check_ticket_status"
        ),
        sa.PrimaryKeyConstraint("id")
    )


def downgrade() -> None:
    op.drop_table("tickets")
