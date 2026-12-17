from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings, validate_production_settings
from app.routes import router

validate_production_settings()
app = FastAPI(title=settings.app_name, version="0.2.0", description="Mashhad AI Creative Studio API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
)
app.include_router(router)

@app.get("/health", tags=["operations"])
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "api"}

@app.get("/ready", tags=["operations"])
async def ready() -> dict[str, str]:
    return {"status": "ready", "checks": "process-only"}
