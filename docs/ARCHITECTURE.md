# Architecture decisions

## Product direction

Mashhad is an Arabic-first creative studio for individuals, stores, companies and creators. Ready-made services should become automated; customized services may include human review.

## Current runtime topology

- Next.js frontend with Arabic RTL UI.
- Next.js route handlers as a same-origin backend-for-frontend layer.
- FastAPI application API.
- PostgreSQL system of record with Alembic migrations.
- Redis-compatible service reserved for queue/cache.
- Independent worker container scaffold.
- Future private object storage for customer assets.
- Future provider adapters for local and optional hosted AI/media engines.

## Implemented domain model

- User
- Workspace
- Membership (owner role at registration)
- Project

Every project belongs to a workspace. The API verifies the authenticated user's membership before listing or creating projects in that workspace.

## Security boundaries

1. Tenant membership is checked server-side at every current workspace/project route.
2. Passwords are hashed using Argon2 through pwdlib.
3. API access tokens are signed JWTs with issuer and expiry claims.
4. The browser receives the session token only as an HttpOnly, SameSite=Lax cookie through the Next.js BFF.
5. Provider credentials remain server-side.
6. Customer assets must be private by default.

## Known production gaps

Email verification, password recovery, rate limiting, refresh/revocation, MFA, audit trails, PostgreSQL integration tests, durable job execution, object storage, AI/media providers, billing, monitoring and production deployment are not yet implemented.
