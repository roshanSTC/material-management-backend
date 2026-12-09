"""add closing_date_time, opening_date_time, payment_terms, emd, delivery_schedule, tender_fee, technical_specifications to corrigendums and description, unit, quantity to corrigendum_items

Revision ID: c5d6e7f8a9b0
Revises: b4c5d6e7f8a9
Create Date: 2026-12-09 14:33:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c5d6e7f8a9b0'
down_revision = 'b4c5d6e7f8a9'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('corrigendums', schema=None) as batch_op:
        batch_op.add_column(sa.Column('closing_date_time', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('opening_date_time', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('payment_terms', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('emd', sa.String(length=100), nullable=True))
        batch_op.add_column(sa.Column('delivery_schedule', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('tender_fee', sa.String(length=100), nullable=True))
        batch_op.add_column(sa.Column('technical_specifications', sa.Text(), nullable=True))

    with op.batch_alter_table('corrigendum_items', schema=None) as batch_op:
        batch_op.add_column(sa.Column('description', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('unit', sa.String(length=50), nullable=True))
        batch_op.add_column(sa.Column('quantity', sa.Numeric(precision=15, scale=3), nullable=True))


def downgrade():
    with op.batch_alter_table('corrigendum_items', schema=None) as batch_op:
        batch_op.drop_column('quantity')
        batch_op.drop_column('unit')
        batch_op.drop_column('description')

    with op.batch_alter_table('corrigendums', schema=None) as batch_op:
        batch_op.drop_column('technical_specifications')
        batch_op.drop_column('tender_fee')
        batch_op.drop_column('delivery_schedule')
        batch_op.drop_column('emd')
        batch_op.drop_column('payment_terms')
        batch_op.drop_column('opening_date_time')
        batch_op.drop_column('closing_date_time')
