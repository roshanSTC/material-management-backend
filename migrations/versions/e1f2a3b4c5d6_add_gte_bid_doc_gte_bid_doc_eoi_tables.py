"""add global_tender_enquiries, bid_document_gtes, and bid_document_eois tables

Revision ID: e1f2a3b4c5d6
Revises: d9e8f7a6b5c4
Create Date: 2026-12-08 11:03:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e1f2a3b4c5d6'
down_revision = 'd9e8f7a6b5c4'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'global_tender_enquiries',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('customer_name', sa.String(length=255), nullable=True),
        sa.Column('tender_title', sa.String(length=255), nullable=True),
        sa.Column('tender_no', sa.String(length=100), nullable=True),
        sa.Column('tender_issue_date', sa.Date(), nullable=True),
        sa.Column('closing_date_time', sa.DateTime(), nullable=True),
        sa.Column('opening_date_time', sa.DateTime(), nullable=True),
        sa.Column('tender_fee', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('emd', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('mode_of_submission', sa.String(length=100), nullable=True),
        sa.Column('validity', sa.String(length=100), nullable=True),
        sa.Column('delivery_terms', sa.String(length=100), nullable=True),
        sa.Column('delivery_period', sa.String(length=100), nullable=True),
        sa.Column('payment_terms', sa.String(length=255), nullable=True),
        sa.Column('warranty_period', sa.String(length=100), nullable=True),
        sa.Column('currency', sa.String(length=20), nullable=True),
        sa.Column('remark', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=True),
        sa.Column('form_code', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_global_tender_enquiries_project_id', 'global_tender_enquiries', ['project_id'])

    op.create_table(
        'global_tender_enquiry_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('global_tender_enquiry_id', sa.Integer(), nullable=False),
        sa.Column('sr_no', sa.Integer(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('unit', sa.String(length=50), nullable=True),
        sa.Column('quantity', sa.Numeric(precision=15, scale=3), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['global_tender_enquiry_id'], ['global_tender_enquiries.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_global_tender_enquiry_items_global_tender_enquiry_id', 'global_tender_enquiry_items', ['global_tender_enquiry_id'])

    op.create_table(
        'bid_document_gtes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('customer_name', sa.String(length=255), nullable=True),
        sa.Column('tender_title', sa.String(length=255), nullable=True),
        sa.Column('tender_no', sa.String(length=100), nullable=True),
        sa.Column('tender_issue_date', sa.Date(), nullable=True),
        sa.Column('total_no_corrigendum_issued', sa.Integer(), nullable=True),
        sa.Column('bid_submission_date', sa.Date(), nullable=True),
        sa.Column('delivery_terms', sa.String(length=100), nullable=True),
        sa.Column('delivery_period', sa.String(length=100), nullable=True),
        sa.Column('bid_validity', sa.String(length=100), nullable=True),
        sa.Column('payment_terms', sa.String(length=255), nullable=True),
        sa.Column('warranty_period', sa.String(length=100), nullable=True),
        sa.Column('gst_pct', sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column('currency', sa.String(length=20), nullable=True),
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
    op.create_index('ix_bid_document_gtes_project_id', 'bid_document_gtes', ['project_id'])

    op.create_table(
        'bid_document_gte_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('bid_document_gte_id', sa.Integer(), nullable=False),
        sa.Column('sr_no', sa.Integer(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('hsn_sac', sa.String(length=50), nullable=True),
        sa.Column('quantity', sa.Numeric(precision=15, scale=3), nullable=True),
        sa.Column('unit_price', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('total_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['bid_document_gte_id'], ['bid_document_gtes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_bid_document_gte_items_bid_document_gte_id', 'bid_document_gte_items', ['bid_document_gte_id'])

    op.create_table(
        'bid_document_eois',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('eoi_title', sa.String(length=255), nullable=True),
        sa.Column('eoi_no', sa.String(length=100), nullable=True),
        sa.Column('eoi_date', sa.Date(), nullable=True),
        sa.Column('total_no_corrigendum_issued', sa.Integer(), nullable=True),
        sa.Column('bid_submission_date', sa.Date(), nullable=True),
        sa.Column('currency', sa.String(length=20), nullable=True),
        sa.Column('total_net_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('total_gross_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('total_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('remark', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=True),
        sa.Column('form_code', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_bid_document_eois_project_id', 'bid_document_eois', ['project_id'])

    op.create_table(
        'bid_document_eoi_items',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('bid_document_eoi_id', sa.Integer(), nullable=False),
        sa.Column('sr_no', sa.Integer(), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('hsn_sac', sa.String(length=50), nullable=True),
        sa.Column('quantity', sa.Numeric(precision=15, scale=3), nullable=True),
        sa.Column('unit_price', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('total_amount', sa.Numeric(precision=15, scale=2), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['bid_document_eoi_id'], ['bid_document_eois.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_bid_document_eoi_items_bid_document_eoi_id', 'bid_document_eoi_items', ['bid_document_eoi_id'])


def downgrade():
    op.drop_index('ix_bid_document_eoi_items_bid_document_eoi_id', table_name='bid_document_eoi_items')
    op.drop_table('bid_document_eoi_items')
    op.drop_index('ix_bid_document_eois_project_id', table_name='bid_document_eois')
    op.drop_table('bid_document_eois')

    op.drop_index('ix_bid_document_gte_items_bid_document_gte_id', table_name='bid_document_gte_items')
    op.drop_table('bid_document_gte_items')
    op.drop_index('ix_bid_document_gtes_project_id', table_name='bid_document_gtes')
    op.drop_table('bid_document_gtes')

    op.drop_index('ix_global_tender_enquiry_items_global_tender_enquiry_id', table_name='global_tender_enquiry_items')
    op.drop_table('global_tender_enquiry_items')
    op.drop_index('ix_global_tender_enquiries_project_id', table_name='global_tender_enquiries')
    op.drop_table('global_tender_enquiries')
