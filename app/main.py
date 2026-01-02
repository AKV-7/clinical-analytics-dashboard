"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routers import health_router, ingestion_router, analytics_router


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    init_db()
    yield
    # Shutdown
    pass


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    ## Clinical Real-World Data Analytics Platform
    
    A backend system for ingesting, storing, and analyzing structured clinical-style data.
    
    ### Features
    - **Data Ingestion**: Bulk insert patients, diagnoses, treatments, and outcomes via JSON or CSV
    - **Analytics**: Aggregated statistics and reporting for dashboards
    - **REST API**: Clean, well-documented API following REST standards
    
    ### Data Disclaimer
    This platform uses synthetic and publicly inspired clinical-style data for educational 
    and engineering purposes only. No real patient data is used.
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router)
app.include_router(ingestion_router)
app.include_router(analytics_router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health"
    }
