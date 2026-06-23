"""Add news_analysis table and stock_analysis score columns

Revision ID: f3a91c2d7b10
Revises: 86c818ee2faf
Create Date: 2026-06-23 21:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'f3a91c2d7b10'
down_revision: Union[str, Sequence[str], None] = '86c818ee2faf'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('stock_analysis', sa.Column('grade', sa.String(), nullable=True))
    op.add_column('stock_analysis', sa.Column('crew_report', sa.String(), nullable=True))

    op.create_table('news_analysis',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('ticker', sa.String(), nullable=False),
        sa.Column('headline', sa.String(), nullable=False),
        sa.Column('source', sa.String(), nullable=True),
        sa.Column('url', sa.String(), nullable=True),
        sa.Column('sentiment', sa.String(), nullable=True),
        sa.Column('impact', sa.String(), nullable=True),
        sa.Column('confidence', sa.Integer(), nullable=True),
        sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_news_analysis_id'), 'news_analysis', ['id'], unique=False)
    op.create_index(op.f('ix_news_analysis_ticker'), 'news_analysis', ['ticker'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_news_analysis_ticker'), table_name='news_analysis')
    op.drop_index(op.f('ix_news_analysis_id'), table_name='news_analysis')
    op.drop_table('news_analysis')
    op.drop_column('stock_analysis', 'crew_report')
    op.drop_column('stock_analysis', 'grade')
