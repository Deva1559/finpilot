"""Add password auth to users

Revision ID: e8dc0bd843dc
Revises: f3a91c2d7b10
Create Date: 2026-06-23 22:12:19.606008

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e8dc0bd843dc'
down_revision: Union[str, Sequence[str], None] = 'f3a91c2d7b10'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table('users') as batch_op:
        batch_op.add_column(sa.Column('hashed_password', sa.String(), nullable=True))
        batch_op.alter_column('firebase_uid', existing_type=sa.VARCHAR(), nullable=True)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('users') as batch_op:
        batch_op.alter_column('firebase_uid', existing_type=sa.VARCHAR(), nullable=False)
        batch_op.drop_column('hashed_password')
