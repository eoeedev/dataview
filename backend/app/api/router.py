"""전체 API 라우터 조립"""
from fastapi import FastAPI

from app.api.routes import batch_jobs, connections, dashboard, data_views, health, logs


def include_routers(app: FastAPI) -> None:
    """FastAPI 앱에 모든 라우터를 등록한다."""
    app.include_router(health.router, prefix="/api", tags=["health"])
    app.include_router(dashboard.router, tags=["dashboard"])
    app.include_router(connections.router, tags=["connections"])
    app.include_router(data_views.router, tags=["data-views"])
    app.include_router(batch_jobs.router, tags=["batch-jobs"])
    app.include_router(logs.router, tags=["logs"])
