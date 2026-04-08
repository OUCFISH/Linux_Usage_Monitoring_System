from fastapi import APIRouter

from app.api.routes import alerts, overview, processes, quotas, users


api_router = APIRouter()
api_router.include_router(overview.router, prefix="/overview", tags=["overview"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(processes.router, prefix="/processes", tags=["processes"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(quotas.router, prefix="/quotas", tags=["quotas"])

