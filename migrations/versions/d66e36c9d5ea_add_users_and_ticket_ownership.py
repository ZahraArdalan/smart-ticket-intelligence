
"""add users and ticket ownership

Revision ID: d66e36c9d5ea
Revises:
Create Date: 2026-12-08 13:40:30.053149

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd66e36c9d5ea'
down_revision: Union[str, Sequence[str], None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Apply database changes."""

    # 1. Create users table
    op.create_table(
        'users',
        sa.Column(
            'id',
            sa.BigInteger(),
            sa.Identity(always=True),
            nullable=False
        ),
        sa.Column(
            'email',
            sa.String(length=255),
            nullable=False
        ),
        sa.Column(
            'password_hash',
            sa.String(length=255),
            nullable=False
        ),
        sa.Column(
            'is_active',
            sa.Boolean(),
            server_default=sa.text('true'),
            nullable=False
        ),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=False
        ),
        sa.PrimaryKeyConstraint('id')
    )

    # 2. Create unique index for email
    op.create_index(
        'ix_users_email',
        'users',
        ['email'],
        unique=True
    )

    # 3. Add nullable user_id to existing tickets
    op.add_column(
        'tickets',
        sa.Column(
            'user_id',
            sa.BigInteger(),
            nullable=True
        )
    )

    # 4. Connect tickets to users
    op.create_foreign_key(
        'fk_tickets_user_id_users',
        'tickets',
        'users',
        ['user_id'],
        ['id'],
        ondelete='SET NULL'
    )


def downgrade() -> None:
    """Revert database changes."""

    # 1. Remove foreign key
    op.drop_constraint(
        'fk_tickets_user_id_users',
        'tickets',
        type_='foreignkey'
    )

    # 2. Remove user_id column
    op.drop_column(
        'tickets',
        'user_id'
    )

    # 3. Remove email index
    op.drop_index(
        'ix_users_email',
        table_name='users'
    )

    # 4. Remove users table
    op.drop_table('users')
