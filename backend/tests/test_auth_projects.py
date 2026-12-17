from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.main import app

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def override_get_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def register(email: str):
    return client.post("/auth/register", json={"email": email, "full_name": "Test User", "password": "correct-horse-battery", "workspace_name": "Test Workspace"})

def auth(token: str):
    return {"Authorization": f"Bearer {token}"}

def test_register_login_and_me():
    response = register("one@example.com")
    assert response.status_code == 201
    token = response.json()["access_token"]
    assert response.json()["workspaces"][0]["role"] == "owner"
    me = client.get("/auth/me", headers=auth(token))
    assert me.status_code == 200
    assert me.json()["email"] == "one@example.com"
    assert client.post("/auth/login", json={"email": "one@example.com", "password": "correct-horse-battery"}).status_code == 200

def test_duplicate_email_rejected():
    register("duplicate@example.com")
    assert register("duplicate@example.com").status_code == 409

def test_tenant_isolation_for_projects():
    first = register("tenant-a@example.com").json()
    second = register("tenant-b@example.com").json()
    workspace_a, workspace_b = first["workspaces"][0]["id"], second["workspaces"][0]["id"]
    token_a, token_b = first["access_token"], second["access_token"]
    created = client.post(f"/workspaces/{workspace_a}/projects", json={"title": "Private project", "brief": "Tenant A"}, headers=auth(token_a))
    assert created.status_code == 201
    own = client.get(f"/workspaces/{workspace_a}/projects", headers=auth(token_a))
    assert len(own.json()) == 1
    foreign = client.get(f"/workspaces/{workspace_a}/projects", headers=auth(token_b))
    assert foreign.status_code == 404
    assert client.get(f"/workspaces/{workspace_b}/projects", headers=auth(token_b)).json() == []

def test_project_update_and_delete_are_scoped():
    owner = register("project-owner@example.com").json()
    other = register("project-other@example.com").json()
    workspace_id = owner["workspaces"][0]["id"]
    project = client.post(f"/workspaces/{workspace_id}/projects", json={"title": "Draft"}, headers=auth(owner["access_token"])).json()
    updated = client.patch(
        f"/workspaces/{workspace_id}/projects/{project['id']}",
        json={"title": "Campaign brief", "status": "planning"},
        headers=auth(owner["access_token"]),
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Campaign brief"
    assert updated.json()["status"] == "planning"
    denied = client.patch(
        f"/workspaces/{workspace_id}/projects/{project['id']}",
        json={"title": "Hijack"},
        headers=auth(other["access_token"]),
    )
    assert denied.status_code == 404
    deleted = client.delete(
        f"/workspaces/{workspace_id}/projects/{project['id']}",
        headers=auth(owner["access_token"]),
    )
    assert deleted.status_code == 204
    missing = client.get(f"/workspaces/{workspace_id}/projects", headers=auth(owner["access_token"]))
    assert missing.json() == []

def test_invalid_project_status_rejected():
    owner = register("status-owner@example.com").json()
    workspace_id = owner["workspaces"][0]["id"]
    project = client.post(f"/workspaces/{workspace_id}/projects", json={"title": "Draft"}, headers=auth(owner["access_token"])).json()
    response = client.patch(
        f"/workspaces/{workspace_id}/projects/{project['id']}",
        json={"status": "not-a-real-status"},
        headers=auth(owner["access_token"]),
    )
    assert response.status_code == 422

def test_postgres_url_normalization():
    from app.database import normalize_database_url
    assert normalize_database_url("postgres://user:pass@host/db") == "postgresql+psycopg://user:pass@host/db"
    assert normalize_database_url("postgresql://user:pass@host/db") == "postgresql+psycopg://user:pass@host/db"
    assert normalize_database_url("sqlite:///./test.db") == "sqlite:///./test.db"


def test_custom_production_order_requires_review_and_follows_lifecycle():
    owner = register("order-owner@example.com").json()
    workspace_id = owner["workspaces"][0]["id"]
    headers = auth(owner["access_token"])
    created = client.post(
        f"/workspaces/{workspace_id}/production-orders",
        json={"service_type": "custom", "service_name": "حملة إعلانية مخصصة", "brief": "إعلان لافتتاح متجر جديد"},
        headers=headers,
    )
    assert created.status_code == 201
    order = created.json()
    assert order["status"] == "awaiting_review"
    approved = client.patch(
        f"/workspaces/{workspace_id}/production-orders/{order['id']}",
        json={"status": "approved"},
        headers=headers,
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"
    invalid = client.patch(
        f"/workspaces/{workspace_id}/production-orders/{order['id']}",
        json={"status": "delivered"},
        headers=headers,
    )
    assert invalid.status_code == 409

def test_production_orders_are_isolated_between_workspaces():
    first = register("order-tenant-a@example.com").json()
    second = register("order-tenant-b@example.com").json()
    workspace_a = first["workspaces"][0]["id"]
    workspace_b = second["workspaces"][0]["id"]
    created = client.post(
        f"/workspaces/{workspace_a}/production-orders",
        json={"service_type": "ready", "service_name": "فيديو قصير", "brief": "فيديو منتج مدته 15 ثانية"},
        headers=auth(first["access_token"]),
    )
    assert created.status_code == 201
    assert created.json()["status"] == "queued"
    own = client.get(f"/workspaces/{workspace_a}/production-orders", headers=auth(first["access_token"]))
    foreign = client.get(f"/workspaces/{workspace_a}/production-orders", headers=auth(second["access_token"]))
    other_workspace = client.get(f"/workspaces/{workspace_b}/production-orders", headers=auth(second["access_token"]))
    assert len(own.json()) == 1
    assert foreign.status_code == 404
    assert other_workspace.json() == []


# Production configuration must never silently fall back to local SQLite.
def test_production_requires_postgres_and_direct_migration_url(monkeypatch):
    from app.config import settings, validate_production_settings

    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "jwt_secret_key", "x" * 48)
    monkeypatch.setattr(settings, "database_url", "postgresql://app:secret@ep-example-pooler.region.aws.neon.tech/appdb?sslmode=require")
    monkeypatch.setenv("MIGRATION_DATABASE_URL", "postgresql://app:secret@ep-example.region.aws.neon.tech/appdb?sslmode=require")
    validate_production_settings()


def test_production_rejects_sqlite_database(monkeypatch):
    import pytest
    from app.config import settings, validate_production_settings

    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "jwt_secret_key", "x" * 48)
    monkeypatch.setattr(settings, "database_url", "sqlite:///./mashhad_dev.db")
    monkeypatch.setenv("MIGRATION_DATABASE_URL", "postgresql://app:secret@ep-example.region.aws.neon.tech/appdb")
    with pytest.raises(RuntimeError, match="DATABASE_URL must be a PostgreSQL"):
        validate_production_settings()


def test_production_rejects_pooled_migration_url(monkeypatch):
    import pytest
    from app.config import settings, validate_production_settings

    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "jwt_secret_key", "x" * 48)
    monkeypatch.setattr(settings, "database_url", "postgresql://app:secret@ep-example-pooler.region.aws.neon.tech/appdb")
    monkeypatch.setenv("MIGRATION_DATABASE_URL", "postgresql://app:secret@ep-example-pooler.region.aws.neon.tech/appdb")
    with pytest.raises(RuntimeError, match="direct \(non-pooler\) endpoint"):
        validate_production_settings()
