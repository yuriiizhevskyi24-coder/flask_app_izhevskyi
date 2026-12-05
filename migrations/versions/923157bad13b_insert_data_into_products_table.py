
"""Insert data into products table

Revision ID: 923157bad13b
Revises: 56973c10ab41
"""

from alembic import op
import sqlalchemy as sa


revision = '923157bad13b'
down_revision = '56973c10ab41'
branch_labels = None
depends_on = None


def upgrade():
    products = sa.table(
        'products',
        sa.column('id', sa.Integer),
        sa.column('name', sa.String),
        sa.column('price', sa.Float),
        sa.column('category_id', sa.Integer),
        sa.column('active', sa.Boolean),
        sa.column('created_at', sa.DateTime)
    )

    connection = op.get_bind()

    category_id = connection.execute(
        sa.text("SELECT id FROM categories WHERE name = 'Laptops'")
    ).scalar()

    connection.execute(
        products.insert().values(
            name='Migration Product',
            price=250,
            category_id=category_id,
            active=True,
            created_at=sa.func.current_timestamp()
        )
    )


def downgrade():
    op.execute(
        sa.text("DELETE FROM products WHERE name = 'Migration Product'")
    )
