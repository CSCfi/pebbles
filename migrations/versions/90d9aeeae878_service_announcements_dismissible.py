"""service announcements is_dismissible and updated_at

Revision ID: 90d9aeeae878
Revises: f0df02b63c05
Create Date: 2026-11-20 10:00:00.000000

"""

# revision identifiers, used by Alembic.
revision = '90d9aeeae878'
down_revision = 'f0df02b63c05'

import sqlalchemy as sa
from alembic import op


def upgrade():
    op.add_column('service_announcements', sa.Column(
        'is_dismissible', sa.Boolean(), server_default=sa.text('true'), nullable=False))
    op.add_column('service_announcements', sa.Column(
        'updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False))
    op.execute('UPDATE service_announcements SET updated_at = created_at WHERE created_at IS NOT NULL')


def downgrade():
    op.drop_column('service_announcements', 'updated_at')
    op.drop_column('service_announcements', 'is_dismissible')
