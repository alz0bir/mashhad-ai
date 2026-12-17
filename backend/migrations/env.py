import os
from logging.config import fileConfig
from urllib.parse import urlsplit

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.config import settings
from app.database import Base, normalize_database_url
from app import models  # noqa: F401

config = context.config

# Use Neon's direct (non-pooler) endpoint for schema migrations.
# The application itself uses DATABASE_URL, which may use Neon's pooler.
migration_url = os.getenv("MIGRATION_DATABASE_URL")
if settings.app_env.lower() == "production" and not migration_url:
    raise RuntimeError("MIGRATION_DATABASE_URL is required in production; configure Neon's direct endpoint in Render")
if migration_url and "-pooler" in (urlsplit(migration_url).hostname or ""):
    raise RuntimeError("MIGRATION_DATABASE_URL must use Neon's direct (non-pooler) endpoint")
database_url = normalize_database_url(migration_url or settings.database_url)
config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
if config.config_file_name is not None:
    fileConfig(config.config_file_name)
target_metadata = Base.metadata

def run_migrations_offline() -> None:
    context.configure(url=database_url, target_metadata=target_metadata, literal_binds=True, dialect_opts={"paramstyle": "named"})
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    connectable = engine_from_config(config.get_section(config.config_ini_section, {}), prefix="sqlalchemy.", poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
