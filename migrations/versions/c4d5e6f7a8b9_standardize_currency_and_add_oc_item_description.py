"""standardize currency fields on currency and restore description on supplier_order_confirmation_items

Revision ID: c4d5e6f7a8b9
Revises: b3c4d5e6f7a8
Create Date: 2026-12-01 16:10:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "c4d5e6f7a8b9"
down_revision = "b3c4d5e6f7a8"
branch_labels = None
depends_on = None


_CURRENCY_EXPR = """
    CASE
        WHEN currency_unit IS NOT NULL AND TRIM(currency_unit) <> '' THEN
            CASE TRIM(currency_unit)
                WHEN '₹' THEN 'INR'
                WHEN '$' THEN 'USD'
                WHEN '€' THEN 'EUR'
                WHEN '£' THEN 'GBP'
                ELSE UPPER(TRIM(currency_unit))
            END
        WHEN currency_symbol IS NOT NULL AND TRIM(currency_symbol) <> '' THEN
            CASE TRIM(currency_symbol)
                WHEN '₹' THEN 'INR'
                WHEN '$' THEN 'USD'
                WHEN '€' THEN 'EUR'
                WHEN '£' THEN 'GBP'
                ELSE UPPER(TRIM(currency_symbol))
            END
        ELSE NULL
    END
"""


def upgrade():
    # 1. Restore description on supplier_order_confirmation_items
    with op.batch_alter_table("supplier_order_confirmation_items", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column("description", sa.String(length=500), nullable=False, server_default="")
        )
    with op.batch_alter_table("supplier_order_confirmation_items", schema=None) as batch_op:
        batch_op.alter_column("description", server_default=None)

    # 2. Replace currency_unit / currency_symbol with currency on bid_submissions,
    #    notification_awards, purchase_orders, and customer_quotations
    for table_name in (
        "bid_submissions",
        "notification_awards",
        "purchase_orders",
        "customer_quotations",
    ):
        with op.batch_alter_table(table_name, schema=None) as batch_op:
            batch_op.add_column(sa.Column("currency", sa.String(length=20), nullable=True))

        op.execute(f"UPDATE {table_name} SET currency = {_CURRENCY_EXPR}")

        with op.batch_alter_table(table_name, schema=None) as batch_op:
            batch_op.drop_column("currency_symbol")
            batch_op.drop_column("currency_unit")

    # 3. Standardize supplier_quotations on currency only
    op.execute(
        f"""
        UPDATE supplier_quotations
        SET currency = COALESCE(
            NULLIF(
                CASE TRIM(COALESCE(currency, ''))
                    WHEN '₹' THEN 'INR'
                    WHEN '$' THEN 'USD'
                    WHEN '€' THEN 'EUR'
                    WHEN '£' THEN 'GBP'
                    ELSE UPPER(TRIM(COALESCE(currency, '')))
                END,
                ''
            ),
            {_CURRENCY_EXPR}
        )
        """
    )
    with op.batch_alter_table("supplier_quotations", schema=None) as batch_op:
        batch_op.drop_column("currency_symbol")
        batch_op.drop_column("currency_unit")

    # 4. Standardize supplier_order_confirmations on currency only
    with op.batch_alter_table("supplier_order_confirmations", schema=None) as batch_op:
        batch_op.add_column(sa.Column("currency", sa.String(length=20), nullable=True))

    op.execute(
        """
        UPDATE supplier_order_confirmations
        SET currency = CASE
            WHEN currency_unit IS NOT NULL AND TRIM(currency_unit) <> '' THEN
                CASE TRIM(currency_unit)
                    WHEN '₹' THEN 'INR'
                    WHEN '$' THEN 'USD'
                    WHEN '€' THEN 'EUR'
                    WHEN '£' THEN 'GBP'
                    ELSE UPPER(TRIM(currency_unit))
                END
            ELSE NULL
        END
        """
    )
    with op.batch_alter_table("supplier_order_confirmations", schema=None) as batch_op:
        batch_op.drop_column("currency_unit")

    # 5. Normalize historical project_steps.data JSONB currency keys
    op.execute(
        """
        UPDATE project_steps
        SET data = CASE
            WHEN COALESCE(
                NULLIF(UPPER(TRIM(data->>'currency')), ''),
                CASE TRIM(COALESCE(data->>'currency_unit', ''))
                    WHEN '₹' THEN 'INR'
                    WHEN '$' THEN 'USD'
                    WHEN '€' THEN 'EUR'
                    WHEN '£' THEN 'GBP'
                    WHEN '' THEN NULL
                    ELSE UPPER(TRIM(data->>'currency_unit'))
                END,
                CASE TRIM(COALESCE(data->>'currency_symbol', ''))
                    WHEN '₹' THEN 'INR'
                    WHEN '$' THEN 'USD'
                    WHEN '€' THEN 'EUR'
                    WHEN '£' THEN 'GBP'
                    ELSE NULL
                END
            ) IS NOT NULL
            THEN (data - 'currency_unit' - 'currency_symbol') || jsonb_build_object(
                'currency',
                COALESCE(
                    NULLIF(UPPER(TRIM(data->>'currency')), ''),
                    CASE TRIM(COALESCE(data->>'currency_unit', ''))
                        WHEN '₹' THEN 'INR'
                        WHEN '$' THEN 'USD'
                        WHEN '€' THEN 'EUR'
                        WHEN '£' THEN 'GBP'
                        WHEN '' THEN NULL
                        ELSE UPPER(TRIM(data->>'currency_unit'))
                    END,
                    CASE TRIM(COALESCE(data->>'currency_symbol', ''))
                        WHEN '₹' THEN 'INR'
                        WHEN '$' THEN 'USD'
                        WHEN '€' THEN 'EUR'
                        WHEN '£' THEN 'GBP'
                        ELSE NULL
                    END
                )
            )
            ELSE data - 'currency_unit' - 'currency_symbol'
        END
        WHERE data IS NOT NULL
          AND (data ? 'currency_unit' OR data ? 'currency_symbol')
        """
    )


def downgrade():
    with op.batch_alter_table("supplier_order_confirmations", schema=None) as batch_op:
        batch_op.add_column(sa.Column("currency_unit", sa.String(length=20), nullable=True))
    op.execute("UPDATE supplier_order_confirmations SET currency_unit = currency")
    with op.batch_alter_table("supplier_order_confirmations", schema=None) as batch_op:
        batch_op.drop_column("currency")

    with op.batch_alter_table("supplier_quotations", schema=None) as batch_op:
        batch_op.add_column(sa.Column("currency_unit", sa.String(length=20), nullable=True))
        batch_op.add_column(sa.Column("currency_symbol", sa.String(length=20), nullable=True))
    op.execute("UPDATE supplier_quotations SET currency_unit = currency")

    for table_name in (
        "customer_quotations",
        "purchase_orders",
        "notification_awards",
        "bid_submissions",
    ):
        with op.batch_alter_table(table_name, schema=None) as batch_op:
            batch_op.add_column(sa.Column("currency_unit", sa.String(length=20), nullable=True))
            batch_op.add_column(sa.Column("currency_symbol", sa.String(length=20), nullable=True))
        op.execute(f"UPDATE {table_name} SET currency_unit = currency")
        with op.batch_alter_table(table_name, schema=None) as batch_op:
            batch_op.drop_column("currency")

    with op.batch_alter_table("supplier_order_confirmation_items", schema=None) as batch_op:
        batch_op.drop_column("description")
