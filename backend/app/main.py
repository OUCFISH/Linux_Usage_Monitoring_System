from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.services.monitoring_runtime import runtime


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="API for host resource monitoring, per-user usage tracking, and alerting.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:15173",
        "http://localhost:15173",
        "http://10.0.34.180:15173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.on_event("startup")
def startup_event() -> None:
    runtime.start(settings.collect_interval_seconds)


@app.on_event("shutdown")
def shutdown_event() -> None:
    runtime.stop()


@app.get("/health", tags=["system"])
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "environment": settings.app_env}
