"""Add users, tags and post relationships

Revision ID: c81d4e9a7b20
Revises: 923157bad13b
"""

from alembic import op
import sqlalchemy as sa


revision = "c81d4e9a7b20"
down_revision = "923157bad13b"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("username", sa.String(length=80), nullable=False),
        sa.Column("email", sa.String(length=120), nullable=False),
        sa.Column("password", sa.String(length=255), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("username", name="uq_users_username"),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_table(
        "tags",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_tags"),
        sa.UniqueConstraint("name", name="uq_tags_name"),
    )
    op.create_table(
        "post_tags",
        sa.Column("post_id", sa.Integer(), nullable=False),
        sa.Column("tag_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["post_id"], ["posts.id"], name="fk_post_tags_post_id_posts"
        ),
        sa.ForeignKeyConstraint(
            ["tag_id"], ["tags.id"], name="fk_post_tags_tag_id_tags"
        ),
        sa.PrimaryKeyConstraint("post_id", "tag_id", name="pk_post_tags"),
    )
    with op.batch_alter_table("posts") as batch_op:
        batch_op.add_column(sa.Column("user_id", sa.Integer(), nullable=True))
        batch_op.create_foreign_key(
            "fk_posts_user_id_users", "users", ["user_id"], ["id"]
        )
        batch_op.drop_column("author")


def downgrade():
    op.drop_table("post_tags")
    with op.batch_alter_table("posts") as batch_op:
        batch_op.add_column(
            sa.Column("author", sa.String(length=20), nullable=False,
                      server_default="Anonymous")
        )
        batch_op.drop_constraint("fk_posts_user_id_users", type_="foreignkey")
        batch_op.drop_column("user_id")
    op.drop_table("tags")
    op.drop_table("users")
