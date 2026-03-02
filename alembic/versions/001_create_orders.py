revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    from sqlalchemy import text
    from alembic import op
    op.execute(text("""
        CREATE TABLE orders (
            id VARCHAR(36) PRIMARY KEY,
            user_id VARCHAR(36) NOT NULL,
            total_cents INTEGER NOT NULL,
            status VARCHAR(50) NOT NULL DEFAULT 'pending',
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
        )
    """))
    op.execute(text("CREATE INDEX ix_orders_user_id ON orders (user_id)"))
    op.execute(text("""
        CREATE TABLE user_sync (
            user_id VARCHAR(36) PRIMARY KEY,
            email VARCHAR(255),
            full_name VARCHAR(255),
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
        )
    """))


def downgrade() -> None:
    from sqlalchemy import text
    from alembic import op
    op.execute(text("DROP TABLE IF EXISTS user_sync"))
    op.execute(text("DROP TABLE IF EXISTS orders"))
