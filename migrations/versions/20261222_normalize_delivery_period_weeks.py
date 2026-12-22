"""normalize delivery_period week strings to integers in project_steps.data

Revision ID: 20261222_delivery_weeks
Revises: 20261222_validity_days
Create Date: 2026-12-22 16:25:00.000000

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = '20261222_delivery_weeks'
down_revision = '20261222_validity_days'
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    if bind.dialect.name != 'postgresql':
        return

    # Normalize project_steps.data JSONB (stores positive integer weeks)
    op.execute(
        """
        UPDATE project_steps
        SET data = jsonb_set(
            data,
            ARRAY['delivery_period'],
            to_jsonb(substring(data->>'delivery_period' FROM '(\\d{1,4})')::int)
        ),
        updated_at = CURRENT_TIMESTAMP
        WHERE data ? 'delivery_period'
          AND jsonb_typeof(data->'delivery_period') = 'string'
          AND data->>'delivery_period' ~* '^\\s*\\d{1,4}(\\s*weeks?.*)?$'
          AND (
              CASE
                  WHEN data->>'delivery_period' ~* '^\\s*\\d{1,4}(\\s*weeks?.*)?$'
                  THEN substring(data->>'delivery_period' FROM '(\\d{1,4})')::int
                  ELSE 0
              END
          ) > 0;
        """
    )


def downgrade():
    # Original free-text suffixes (e.g. "Weeks", "weeks after PO") cannot be losslessly restored.
    pass
