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

def test_register_login_and_me():
    response = register("one@example.com")
    assert response.status_code == 201
    token = response.json()["access_token"]
    assert response.json()["workspaces"][0]["role"] == "owner"
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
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
    created = client.post(f"/workspaces/{workspace_a}/projects", json={"title": "Private project", "brief": "Tenant A"}, headers={"Authorization": f"Bearer {token_a}"})
    assert created.status_code == 201
    own = client.get(f"/workspaces/{workspace_a}/projects", headers={"Authorization": f"Bearer {token_a}"})
    assert len(own.json()) == 1
    foreign = client.get(f"/workspaces/{workspace_a}/projects", headers={"Authorization": f"Bearer {token_b}"})
    assert foreign.status_code == 404
    assert client.get(f"/workspaces/{workspace_b}/projects", headers={"Authorization": f"Bearer {token_b}"}).json() == []

def test_postgres_url_normalization():
    from app.database import normalize_database_url
    assert normalize_database_url("postgres://user:pass@host/db") == "postgresql+psycopg://user:pass@host/db"
    assert normalize_database_url("postgresql://user:pass@host/db") == "postgresql+psycopg://user:pass@host/db"
    assert normalize_database_url("sqlite:///./test.db") == "sqlite:///./test.db"
