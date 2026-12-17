# Architecture decisions

## Product direction
Mashhad is an Arabic-first creative studio for individuals, stores, companies and creators. It will support automated ready-made services and human-reviewed custom work.

## Runtime topology
- Next.js frontend.
- FastAPI application API.
- PostgreSQL system of record.
- Redis-compatible queue/cache.
- Independent background worker process.
- Private object-storage abstraction for customer assets.
- Provider adapters for local and optional hosted AI/media engines.

## Non-negotiable boundaries
1. Tenant isolation is enforced server-side at every data access boundary.
2. Provider credentials remain server-side.
3. Long-running generation runs asynchronously and records durable state.
4. Job execution and credit accounting must be idempotent.
5. Provider-specific code stays behind a common adapter contract.
6. Customer assets are private by default.

## Current implementation status
This repository contains a foundation skeleton and basic API process-health tests. Authentication, persistence, migrations, tenant enforcement, queue consumption, generation providers, billing and production observability are not yet implemented.
