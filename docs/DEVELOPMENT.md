# Development setup

## Prerequisites

- Node.js 20.9+
- Python 3.12
- Docker Compose

## Local start

1. Copy `.env.example` to `.env`.
2. Run `docker compose up --build`.
3. Open the frontend at `http://localhost:3000`.
4. Open API docs at `http://localhost:8000/docs`.

The API container runs `alembic upgrade head` before starting Uvicorn. The frontend calls the API through Next.js route handlers; the access token is stored in an HttpOnly cookie and is not exposed to browser JavaScript.

## Backend tests

```bash
cd backend
python -m pip install -r requirements.txt
pytest -q
```

The tests use an isolated in-memory SQLite database for application behavior. They do not replace a PostgreSQL integration run. Before production, run migrations and tenant-isolation tests against a disposable PostgreSQL instance as part of CI.

## Implemented API routes

- `POST /auth/register` — create a user and an owner workspace.
- `POST /auth/login` — authenticate.
- `GET /auth/me` — authenticated user profile.
- `GET /workspaces` — current user's workspaces.
- `POST /workspaces/{workspace_id}/projects` — create a project after membership check.
- `GET /workspaces/{workspace_id}/projects` — list projects after membership check.

## Next milestone

Add verified email and password recovery, request throttling, session renewal/revocation, then durable background jobs and the creative-engine provider contract. Every tenant-owned read/write must derive tenant context from the authenticated principal, never from an untrusted client-supplied tenant ID.
