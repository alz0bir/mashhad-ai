# Development setup

## Prerequisites
- Node.js 20.9+
- Python 3.12
- Docker Compose

## Local start
1. Copy `.env.example` to `.env`.
2. Run `docker compose up --build`.
3. Open the frontend at `http://localhost:3000`.
4. Check the API at `http://localhost:8000/health`.

The initial API readiness endpoint checks process availability only. Database connectivity, migrations, authentication, tenant isolation and queue readiness are not yet implemented.

## Backend tests
```bash
cd backend
python -m pip install -r requirements.txt
pytest
```

## Next milestone
Add database migrations and repository/service boundaries, then authentication and tenant-scoped authorization. Every tenant-owned read/write must derive tenant context from the authenticated principal, never from an untrusted client-supplied tenant ID.
