"""alter corrigendums.ref_title to Text

Revision ID: a3b4c5d6e7f8
Revises: f2a3b4c5d6e7
Create Date: 2026-12-08 17:18:30.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a3b4c5d6e7f8'
down_revision = 'f2a3b4c5d6e7'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('corrigendums', schema=None) as batch_op:
        batch_op.alter_column('ref_title', existing_type=sa.String(length=255), type_=sa.Text(), existing_nullable=True)


def downgrade():
    with op.batch_alter_table('corrigendums', schema=None) as batch_op:
        batch_op.alter_column('ref_title', existing_type=sa.Text(), type_=sa.String(length=255), existing_nullable=True)
