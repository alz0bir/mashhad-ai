"""Add production orders and review lifecycle."""
from alembic import op
import sqlalchemy as sa

revision = "0002_production_orders"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "production_orders",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("workspace_id", sa.String(36), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="SET NULL"), nullable=True),
        sa.Column("service_type", sa.String(24), nullable=False),
        sa.Column("service_name", sa.String(160), nullable=False),
        sa.Column("brief", sa.Text(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("customer_notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_production_orders_workspace_id", "production_orders", ["workspace_id"])
    op.create_index("ix_production_orders_project_id", "production_orders", ["project_id"])

def downgrade() -> None:
    op.drop_index("ix_production_orders_project_id", table_name="production_orders")
    op.drop_index("ix_production_orders_workspace_id", table_name="production_orders")
    op.drop_table("production_orders")
