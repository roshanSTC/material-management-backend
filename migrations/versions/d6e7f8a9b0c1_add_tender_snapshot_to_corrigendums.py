"""add tender_snapshot to corrigendums

Revision ID: d6e7f8a9b0c1
Revises: c5d6e7f8a9b0
Create Date: 2026-12-09 16:30:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'd6e7f8a9b0c1'
down_revision = 'c5d6e7f8a9b0'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('corrigendums', schema=None) as batch_op:
        batch_op.add_column(sa.Column('tender_snapshot', sa.JSON(), nullable=True))


def downgrade():
    with op.batch_alter_table('corrigendums', schema=None) as batch_op:
        batch_op.drop_column('tender_snapshot')
