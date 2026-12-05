
"""Add Category and Product relationship

Revision ID: f71a6c68c6de
Revises: abedde23e0de
Create Date: 2026-12-05 23:43:39.824005
"""

from alembic import op
import sqlalchemy as sa


revision = 'f71a6c68c6de'
down_revision = 'abedde23e0de'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'categories',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=128), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    with op.batch_alter_table('products', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('category_id', sa.Integer(), nullable=True)
        )
        batch_op.create_foreign_key(
            'fk_products_category_id_categories',
            'categories',
            ['category_id'],
            ['id']
        )


def downgrade():
    with op.batch_alter_table('products', schema=None) as batch_op:
        batch_op.drop_constraint(
            'fk_products_category_id_categories',
            type_='foreignkey'
        )
        batch_op.drop_column('category_id')

    op.drop_table('categories')
