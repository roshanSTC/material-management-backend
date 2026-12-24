"""add opening and closing date_time columns to bid document tables

Revision ID: 20261224_bid_open_close_dt
Revises: 20261222_delivery_weeks
Create Date: 2026-12-24 14:50:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "20261224_bid_open_close_dt"
down_revision = "20261222_delivery_weeks"
branch_labels = None
depends_on = None


_TABLE_COLUMNS = (
    ("bid_submissions", ("closing_date_time", "opening_date_time")),
    ("bid_document_techno_commercials", ("closing_date_time", "opening_date_time")),
    ("bid_document_ltes", ("closing_date_time", "opening_date_time")),
    ("bid_document_stes", ("closing_date_time", "opening_date_time")),
    ("bid_document_icbs", ("closing_date_time", "opening_date_time")),
    ("bid_document_gtes", ("closing_date_time", "opening_date_time")),
    ("bid_document_eois", ("eoi_closing_date_time", "eoi_opening_date_time")),
)


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())

    for table_name, columns in _TABLE_COLUMNS:
        if table_name not in existing_tables:
            continue
        existing_cols = {c["name"] for c in inspector.get_columns(table_name)}
        with op.batch_alter_table(table_name) as batch_op:
            for col_name in columns:
                if col_name not in existing_cols:
                    batch_op.add_column(sa.Column(col_name, sa.DateTime(), nullable=True))


def downgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())

    for table_name, columns in _TABLE_COLUMNS:
        if table_name not in existing_tables:
            continue
        existing_cols = {c["name"] for c in inspector.get_columns(table_name)}
        with op.batch_alter_table(table_name) as batch_op:
            for col_name in columns:
                if col_name in existing_cols:
                    batch_op.drop_column(col_name)
