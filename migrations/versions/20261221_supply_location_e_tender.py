"""add supply_location to e_tenders and bid_document_e_tenders

Revision ID: 20261221_supply_loc
Revises: 20261216_e_tender
Create Date: 2026-12-21 14:18:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '20261221_supply_loc'
down_revision = '20261216_e_tender'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('e_tenders', schema=None) as batch_op:
        batch_op.add_column(sa.Column('supply_location', sa.String(length=255), nullable=True))

    with op.batch_alter_table('bid_document_e_tenders', schema=None) as batch_op:
        batch_op.add_column(sa.Column('supply_location', sa.String(length=255), nullable=True))


def downgrade():
    with op.batch_alter_table('bid_document_e_tenders', schema=None) as batch_op:
        batch_op.drop_column('supply_location')

    with op.batch_alter_table('e_tenders', schema=None) as batch_op:
        batch_op.drop_column('supply_location')
