"""Real PostgreSQL smoke test used by CI.

Run from backend/: python scripts/postgres_smoke.py
The target database must be disposable; this script runs Alembic migrations and
creates then rolls back representative tenant records.
"""
from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.orm import Session

from app.database import normalize_database_url
from app.models import Membership, Project, User, Workspace
from app.security import hash_password

database_url = os.environ.get("DATABASE_URL")
if not database_url:
    raise SystemExit("DATABASE_URL is required for the PostgreSQL smoke test")
if not database_url.startswith(("postgres://", "postgresql://", "postgresql+psycopg://")):
    raise SystemExit("The smoke test requires PostgreSQL; refusing to run against another database")

config = Config("alembic.ini")
config.set_main_option("sqlalchemy.url", normalize_database_url(database_url).replace("%", "%%"))
command.upgrade(config, "head")

engine = create_engine(normalize_database_url(database_url), pool_pre_ping=True)
required_tables = {"users", "workspaces", "memberships", "projects", "production_orders", "alembic_version"}
missing = required_tables - set(inspect(engine).get_table_names())
if missing:
    raise SystemExit(f"PostgreSQL migration is missing tables: {sorted(missing)}")

suffix = uuid.uuid4().hex
with Session(engine) as session:
    transaction = session.begin()
    try:
        user_a = User(email=f"a-{suffix}@example.test", full_name="Tenant A", password_hash=hash_password("smoke-test-password"))
        user_b = User(email=f"b-{suffix}@example.test", full_name="Tenant B", password_hash=hash_password("smoke-test-password"))
        workspace_a = Workspace(name=f"Workspace A {suffix}")
        workspace_b = Workspace(name=f"Workspace B {suffix}")
        session.add_all([user_a, user_b, workspace_a, workspace_b])
        session.flush()
        session.add_all([
            Membership(user_id=user_a.id, workspace_id=workspace_a.id, role="owner"),
            Membership(user_id=user_b.id, workspace_id=workspace_b.id, role="owner"),
        ])
        project = Project(workspace_id=workspace_a.id, title="Isolation smoke test", brief="Tenant A only")
        session.add(project)
        session.flush()

        tenant_a_projects = session.scalars(
            select(Project).join(Membership, Membership.workspace_id == Project.workspace_id)
            .where(Membership.user_id == user_a.id)
        ).all()
        tenant_b_projects = session.scalars(
            select(Project).join(Membership, Membership.workspace_id == Project.workspace_id)
            .where(Membership.user_id == user_b.id)
        ).all()
        assert [item.id for item in tenant_a_projects] == [project.id]
        assert tenant_b_projects == []
        print("PostgreSQL migrations: OK")
        print("PostgreSQL tenant-isolation query: OK")
    finally:
        transaction.rollback()

engine.dispose()
