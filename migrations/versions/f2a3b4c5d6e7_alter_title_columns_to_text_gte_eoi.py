"""alter tender_title and eoi_title to Text for GTE and EOI tables

Revision ID: f2a3b4c5d6e7
Revises: e1f2a3b4c5d6
Create Date: 2026-12-08 16:37:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f2a3b4c5d6e7'
down_revision = 'e1f2a3b4c5d6'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('global_tender_enquiries', schema=None) as batch_op:
        batch_op.alter_column('tender_title', existing_type=sa.String(length=255), type_=sa.Text(), existing_nullable=True)

    with op.batch_alter_table('bid_document_gtes', schema=None) as batch_op:
        batch_op.alter_column('tender_title', existing_type=sa.String(length=255), type_=sa.Text(), existing_nullable=True)

    with op.batch_alter_table('bid_document_eois', schema=None) as batch_op:
        batch_op.alter_column('eoi_title', existing_type=sa.String(length=255), type_=sa.Text(), existing_nullable=True)


def downgrade():
    with op.batch_alter_table('bid_document_eois', schema=None) as batch_op:
        batch_op.alter_column('eoi_title', existing_type=sa.Text(), type_=sa.String(length=255), existing_nullable=True)

    with op.batch_alter_table('bid_document_gtes', schema=None) as batch_op:
        batch_op.alter_column('tender_title', existing_type=sa.Text(), type_=sa.String(length=255), existing_nullable=True)

    with op.batch_alter_table('global_tender_enquiries', schema=None) as batch_op:
        batch_op.alter_column('tender_title', existing_type=sa.Text(), type_=sa.String(length=255), existing_nullable=True)
