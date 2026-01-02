"""Routers package for API endpoints."""

from app.routers.health import router as health_router
from app.routers.ingestion import router as ingestion_router
from app.routers.analytics import router as analytics_router

__all__ = ["health_router", "ingestion_router", "analytics_router"]
