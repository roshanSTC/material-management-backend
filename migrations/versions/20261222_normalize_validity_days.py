"""normalize validity day strings to integers in project_steps.data and dedicated form tables

Revision ID: 20261222_validity_days
Revises: 20261221_clarifications
Create Date: 2026-12-22 15:25:00.000000

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = '20261222_validity_days'
down_revision = '20261221_clarifications'
branch_labels = None
depends_on = None


DEDICATED_VALIDITY_COLUMNS = (
    ('supplier_quotations', 'quotation_validity'),
    ('customer_quotations', 'quotation_validity'),
    ('limited_tender_enquiries', 'tender_validity'),
    ('techno_commercial_tenders', 'tender_validity'),
    ('international_competitive_biddings', 'tender_validity'),
    ('customer_tenders', 'validity'),
    ('global_tender_enquiries', 'validity'),
    ('bid_submissions', 'bid_validity'),
    ('bid_document_techno_commercials', 'bid_validity'),
    ('bid_document_ltes', 'bid_validity'),
    ('bid_document_stes', 'bid_validity'),
    ('bid_document_icbs', 'bid_validity'),
    ('bid_document_gtes', 'bid_validity'),
)


def upgrade():
    bind = op.get_bind()
    if bind.dialect.name != 'postgresql':
        return

    # 1. Normalize project_steps.data JSONB (stores integer days)
    op.execute(
        """
        DO $$
        DECLARE
            validity_key TEXT;
        BEGIN
            FOREACH validity_key IN ARRAY ARRAY[
                'quotation_validity',
                'tender_validity',
                'bid_validity',
                'validity'
            ]
            LOOP
                -- Bare numbers and days (e.g. "90", "90 days", "90 DAYS", "30 Days from opening")
                UPDATE project_steps
                SET data = jsonb_set(
                    data,
                    ARRAY[validity_key],
                    to_jsonb(substring(data->>validity_key FROM '(\\d{1,4})')::int)
                ),
                updated_at = CURRENT_TIMESTAMP
                WHERE data ? validity_key
                  AND jsonb_typeof(data->validity_key) = 'string'
                  AND data->>validity_key ~* '^\\s*\\d{1,4}(\\s*(days?|d)(\\s|$).*)?$'
                  AND data->>validity_key !~ '^\\d{4}[-/]\\d{1,2}[-/]\\d{1,2}'
                  AND data->>validity_key !~ '^\\d{1,2}[-/]\\d{1,2}[-/]\\d{4}'
                  AND (
                      CASE
                          WHEN data->>validity_key ~* '^\\s*\\d{1,4}(\\s*(days?|d)(\\s|$).*)?$'
                          THEN substring(data->>validity_key FROM '(\\d{1,4})')::int
                          ELSE 0
                      END
                  ) > 0;

                -- Weeks -> days (weeks * 7, e.g. "4 weeks" -> 28, "90 WEEKS" -> 630)
                UPDATE project_steps
                SET data = jsonb_set(
                    data,
                    ARRAY[validity_key],
                    to_jsonb(substring(data->>validity_key FROM '(\\d{1,4})')::int * 7)
                ),
                updated_at = CURRENT_TIMESTAMP
                WHERE data ? validity_key
                  AND jsonb_typeof(data->validity_key) = 'string'
                  AND data->>validity_key ~* '^\\s*\\d{1,4}\\s*weeks?(\\s|$).*$'
                  AND (
                      CASE
                          WHEN data->>validity_key ~* '^\\s*\\d{1,4}\\s*weeks?(\\s|$).*$'
                          THEN substring(data->>validity_key FROM '(\\d{1,4})')::int
                          ELSE 0
                      END
                  ) > 0;

                -- Months -> days (months * 30, e.g. "2 months" -> 60, "3 MONTHS" -> 90)
                UPDATE project_steps
                SET data = jsonb_set(
                    data,
                    ARRAY[validity_key],
                    to_jsonb(substring(data->>validity_key FROM '(\\d{1,4})')::int * 30)
                ),
                updated_at = CURRENT_TIMESTAMP
                WHERE data ? validity_key
                  AND jsonb_typeof(data->validity_key) = 'string'
                  AND data->>validity_key ~* '^\\s*\\d{1,4}\\s*months?(\\s|$).*$'
                  AND (
                      CASE
                          WHEN data->>validity_key ~* '^\\s*\\d{1,4}\\s*months?(\\s|$).*$'
                          THEN substring(data->>validity_key FROM '(\\d{1,4})')::int
                          ELSE 0
                      END
                  ) > 0;
            END LOOP;
        END $$;
        """
    )

    # 2. Normalize dedicated VARCHAR(100) form tables (stores numeric day string, e.g. '60')
    for table_name, col_name in DEDICATED_VALIDITY_COLUMNS:
        op.execute(
            f"""
            DO $$
            BEGIN
                IF to_regclass('public.{table_name}') IS NOT NULL THEN
                    -- Days / bare numbers
                    UPDATE {table_name}
                    SET {col_name} = (substring({col_name} FROM '(\\d{{1,4}})')::int)::text
                    WHERE {col_name} IS NOT NULL
                      AND {col_name} ~* '^\\s*\\d{{1,4}}(\\s*(days?|d)(\\s|$).*)?$'
                      AND {col_name} !~ '^\\d{{4}}[-/]\\d{{1,2}}[-/]\\d{{1,2}}'
                      AND {col_name} !~ '^\\d{{1,2}}[-/]\\d{{1,2}}[-/]\\d{{4}}'
                      AND (
                          CASE
                              WHEN {col_name} ~* '^\\s*\\d{{1,4}}(\\s*(days?|d)(\\s|$).*)?$'
                              THEN substring({col_name} FROM '(\\d{{1,4}})')::int
                              ELSE 0
                          END
                      ) > 0;

                    -- Weeks -> days (weeks * 7)
                    UPDATE {table_name}
                    SET {col_name} = (substring({col_name} FROM '(\\d{{1,4}})')::int * 7)::text
                    WHERE {col_name} IS NOT NULL
                      AND {col_name} ~* '^\\s*\\d{{1,4}}\\s*weeks?(\\s|$).*$'
                      AND (
                          CASE
                              WHEN {col_name} ~* '^\\s*\\d{{1,4}}\\s*weeks?(\\s|$).*$'
                              THEN substring({col_name} FROM '(\\d{{1,4}})')::int
                              ELSE 0
                          END
                      ) > 0;

                    -- Months -> days (months * 30)
                    UPDATE {table_name}
                    SET {col_name} = (substring({col_name} FROM '(\\d{{1,4}})')::int * 30)::text
                    WHERE {col_name} IS NOT NULL
                      AND {col_name} ~* '^\\s*\\d{{1,4}}\\s*months?(\\s|$).*$'
                      AND (
                          CASE
                              WHEN {col_name} ~* '^\\s*\\d{{1,4}}\\s*months?(\\s|$).*$'
                              THEN substring({col_name} FROM '(\\d{{1,4}})')::int
                              ELSE 0
                          END
                      ) > 0;
                END IF;
            END $$;
            """
        )


def downgrade():
    # Original free-text suffixes (e.g. "days from opening", "2 months") cannot be losslessly restored.
    pass
