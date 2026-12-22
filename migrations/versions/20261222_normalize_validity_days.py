"""normalize validity day strings to integers in project_steps.data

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


def upgrade():
    bind = op.get_bind()
    if bind.dialect.name != 'postgresql':
        return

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
                -- 1. Bare numbers and days (e.g. "90", "90 days", "90 DAYS", "30 Days from opening")
                UPDATE project_steps
                SET data = jsonb_set(
                    data,
                    ARRAY[validity_key],
                    to_jsonb(substring(data->>validity_key FROM '(\\d{1,4})')::int)
                ),
                updated_at = CURRENT_TIMESTAMP
                WHERE data ? validity_key
                  AND jsonb_typeof(data->validity_key) = 'string'
                  AND data->>validity_key ~* '^\\s*\\d{1,4}(\\s*days?\\b.*)?$'
                  AND data->>validity_key !~ '^\\d{4}[-/]\\d{1,2}[-/]\\d{1,2}'
                  AND data->>validity_key !~ '^\\d{1,2}[-/]\\d{1,2}[-/]\\d{4}'
                  AND (
                      CASE
                          WHEN data->>validity_key ~* '^\\s*\\d{1,4}(\\s*days?\\b.*)?$'
                          THEN substring(data->>validity_key FROM '(\\d{1,4})')::int
                          ELSE 0
                      END
                  ) > 0;

                -- 2. Weeks -> days (weeks * 7, e.g. "4 weeks" -> 28, "90 WEEKS" -> 630)
                UPDATE project_steps
                SET data = jsonb_set(
                    data,
                    ARRAY[validity_key],
                    to_jsonb(substring(data->>validity_key FROM '(\\d{1,4})')::int * 7)
                ),
                updated_at = CURRENT_TIMESTAMP
                WHERE data ? validity_key
                  AND jsonb_typeof(data->validity_key) = 'string'
                  AND data->>validity_key ~* '^\\s*\\d{1,4}\\s*weeks?\\b.*$'
                  AND (
                      CASE
                          WHEN data->>validity_key ~* '^\\s*\\d{1,4}\\s*weeks?\\b.*$'
                          THEN substring(data->>validity_key FROM '(\\d{1,4})')::int
                          ELSE 0
                      END
                  ) > 0;

                -- 3. Months -> days (months * 30, e.g. "3 months" -> 90, "1 MONTH" -> 30)
                UPDATE project_steps
                SET data = jsonb_set(
                    data,
                    ARRAY[validity_key],
                    to_jsonb(substring(data->>validity_key FROM '(\\d{1,4})')::int * 30)
                ),
                updated_at = CURRENT_TIMESTAMP
                WHERE data ? validity_key
                  AND jsonb_typeof(data->validity_key) = 'string'
                  AND data->>validity_key ~* '^\\s*\\d{1,4}\\s*months?\\b.*$'
                  AND (
                      CASE
                          WHEN data->>validity_key ~* '^\\s*\\d{1,4}\\s*months?\\b.*$'
                          THEN substring(data->>validity_key FROM '(\\d{1,4})')::int
                          ELSE 0
                      END
                  ) > 0;
            END LOOP;
        END $$;
        """
    )


def downgrade():
    # Original free-text suffixes (e.g. "days from opening") cannot be losslessly restored.
    pass
