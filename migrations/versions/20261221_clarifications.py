"""add clarification_requests_received and clarification_documents_submitted tables

Revision ID: 20261221_clarifications
Revises: 20261221_supply_loc
Create Date: 2026-12-21 14:52:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '20261221_clarifications'
down_revision = '20261221_supply_loc'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'clarification_requests_received',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('customer_name', sa.String(length=255), nullable=True),
        sa.Column('clarification_received_date', sa.Date(), nullable=True),
        sa.Column('clarification_reference_no', sa.String(length=100), nullable=True),
        sa.Column('clarification_shortfall_details', sa.Text(), nullable=True),
        sa.Column('documents_requested_by_customer', sa.Text(), nullable=True),
        sa.Column('response_due_date', sa.Date(), nullable=True),
        sa.Column('items', sa.JSON(), nullable=True),
        sa.Column('remark', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=True),
        sa.Column('form_code', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_clarification_requests_received_project_id'), 'clarification_requests_received', ['project_id'], unique=False)

    op.create_table(
        'clarification_documents_submitted',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('project_id', sa.Integer(), nullable=False),
        sa.Column('customer_name', sa.String(length=255), nullable=True),
        sa.Column('clarification_received_date', sa.Date(), nullable=True),
        sa.Column('response_submission_date', sa.Date(), nullable=True),
        sa.Column('clarification_points', sa.Text(), nullable=True),
        sa.Column('supporting_documents_submitted', sa.Text(), nullable=True),
        sa.Column('items', sa.JSON(), nullable=True),
        sa.Column('remark', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=True),
        sa.Column('form_code', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_clarification_documents_submitted_project_id'), 'clarification_documents_submitted', ['project_id'], unique=False)


def downgrade():
    op.drop_index(op.f('ix_clarification_documents_submitted_project_id'), table_name='clarification_documents_submitted')
    op.drop_table('clarification_documents_submitted')
    op.drop_index(op.f('ix_clarification_requests_received_project_id'), table_name='clarification_requests_received')
    op.drop_table('clarification_requests_received')
