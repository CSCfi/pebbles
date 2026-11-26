"""user tc_agreement_version

Revision ID: be2aec044b1f
Revises: 90d9aeeae878
Create Date: 2026-11-25 12:00:00.000000

"""

# revision identifiers, used by Alembic.
revision = 'be2aec044b1f'
down_revision = '90d9aeeae878'

from alembic import op
import sqlalchemy as sa


def upgrade():
    op.add_column('users', sa.Column('tc_agreement_version', sa.String(length=64), nullable=True))


def downgrade():
    op.drop_column('users', 'tc_agreement_version')
