"""add e_tenders and bid_document_e_tenders tables

Revision ID: e7f8a9b0c1d2
Revises: d6e7f8a9b0c1
Create Date: 2026-12-16 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '20261216_e_tender'
down_revision = 'd6e7f8a9b0c1'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'e_tenders',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('tender_title', sa.Text(), nullable=True),
        sa.Column('tender_no', sa.String(length=100), nullable=True),
        sa.Column('tender_issue_date', sa.Date(), nullable=True),
        sa.Column('closing_date_time', sa.DateTime(), nullable=True),
        sa.Column('opening_date_time', sa.DateTime(), nullable=True),
        sa.Column('tender_fee', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('emd', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('currency', sa.String(length=20), nullable=True),
        sa.Column('remark', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=True),
        sa.Column('form_code', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_e_tenders_project_id'), 'e_tenders', ['project_id'], unique=False)

    op.create_table(
        'e_tender_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('e_tender_id', sa.Integer(), nullable=False),
        sa.Column('sr_no', sa.Integer(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('unit', sa.String(length=50), nullable=True),
        sa.Column('quantity', sa.Numeric(precision=15, scale=3), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['e_tender_id'], ['e_tenders.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_e_tender_items_e_tender_id'), 'e_tender_items', ['e_tender_id'], unique=False)

    op.create_table(
        'bid_document_e_tenders',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('tender_title', sa.Text(), nullable=True),
        sa.Column('tender_no', sa.String(length=100), nullable=True),
        sa.Column('tender_issue_date', sa.Date(), nullable=True),
        sa.Column('closing_date_time', sa.DateTime(), nullable=True),
        sa.Column('opening_date_time', sa.DateTime(), nullable=True),
        sa.Column('bid_submission_date', sa.Date(), nullable=True),
        sa.Column('corrigendum_issued', sa.Integer(), nullable=True),
        sa.Column('tender_fee', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('emd', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('currency', sa.String(length=20), nullable=True),
        sa.Column('gst_pct', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('total_net_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('total_gross_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('gst_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('total_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('remark', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=True),
        sa.Column('form_code', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_bid_document_e_tenders_project_id'), 'bid_document_e_tenders', ['project_id'], unique=False)

    op.create_table(
        'bid_document_e_tender_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('bid_document_e_tender_id', sa.Integer(), nullable=False),
        sa.Column('sr_no', sa.Integer(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('unit', sa.String(length=50), nullable=True),
        sa.Column('quantity', sa.Numeric(precision=15, scale=3), nullable=True),
        sa.Column('rate', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('total_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['bid_document_e_tender_id'], ['bid_document_e_tenders.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_bid_document_e_tender_items_bid_document_e_tender_id'), 'bid_document_e_tender_items', ['bid_document_e_tender_id'], unique=False)


def downgrade():
    op.drop_index(op.f('ix_bid_document_e_tender_items_bid_document_e_tender_id'), table_name='bid_document_e_tender_items')
    op.drop_table('bid_document_e_tender_items')
    op.drop_index(op.f('ix_bid_document_e_tenders_project_id'), table_name='bid_document_e_tenders')
    op.drop_table('bid_document_e_tenders')
    op.drop_index(op.f('ix_e_tender_items_e_tender_id'), table_name='e_tender_items')
    op.drop_table('e_tender_items')
    op.drop_index(op.f('ix_e_tenders_project_id'), table_name='e_tenders')
    op.drop_table('e_tenders')
