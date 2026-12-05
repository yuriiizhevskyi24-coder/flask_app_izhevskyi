
"""Add active to Product

Revision ID: 8423e42c746f
Revises: f71a6c68c6de
Create Date: 2026-12-05 23:45:50.854061
"""

from alembic import op
import sqlalchemy as sa


revision = '8423e42c746f'
down_revision = 'f71a6c68c6de'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('products', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                'active',
                sa.Boolean(),
                nullable=False,
                server_default=sa.true()
            )
        )


def downgrade():
    with op.batch_alter_table('products', schema=None) as batch_op:
        batch_op.drop_column('active')
