"""alter all title columns to Text

Revision ID: b4c5d6e7f8a9
Revises: a3b4c5d6e7f8
Create Date: 2026-12-08 17:34:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b4c5d6e7f8a9'
down_revision = 'a3b4c5d6e7f8'
branch_labels = None
depends_on = None


_TITLE_COLUMNS = [
    ('bid_document_icbs', 'tender_title', True),
    ('bid_document_ltes', 'tender_title', True),
    ('bid_document_stes', 'tender_title', True),
    ('bid_document_techno_commercials', 'tender_title', True),
    ('bid_submissions', 'tender_title', True),
    ('cost_sheets', 'title', False),
    ('customer_tenders', 'tender_title', True),
    ('expressions_of_interest', 'eoi_title', True),
    ('international_competitive_biddings', 'tender_title', True),
    ('limited_tender_enquiries', 'tender_title', True),
    ('notification_awards', 'nac_title', True),
    ('pqb_bid_documents', 'pqb_title', True),
    ('pre_qualification_bids', 'pqb_title', True),
    ('projects', 'project_title', False),
    ('purchase_orders', 'po_title', False),
    ('techno_commercial_tenders', 'tender_title', True),
]


def upgrade():
    for table, col, nullable in _TITLE_COLUMNS:
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.alter_column(
                col,
                existing_type=sa.String(length=255),
                type_=sa.Text(),
                existing_nullable=nullable,
            )


def downgrade():
    for table, col, nullable in reversed(_TITLE_COLUMNS):
        with op.batch_alter_table(table, schema=None) as batch_op:
            batch_op.alter_column(
                col,
                existing_type=sa.Text(),
                type_=sa.String(length=255),
                existing_nullable=nullable,
            )
