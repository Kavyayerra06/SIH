# Demo Mode Backend - Run Without Database
# This version allows you to explore the API while PostgreSQL is being set up

import logging
import os
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import uvicorn

# Optional configuration management
try:
    from decouple import config
except ImportError:
    # Fallback to environment variables if python-decouple not available
    def config(key, default=None, cast=None):
        value = os.getenv(key, default)
        if cast and value is not None:
            if cast == bool:
                # Handle string values
                if isinstance(value, str):
                    return value.lower() in ('true', '1', 'yes', 'on')
                # Handle boolean values (when default is already bool)
                return bool(value)
            return cast(value)
        return value

# Import routes (but skip database initialization)
from app.routes import auth, reports, admin, notifications, issue_types

# Configuration
DEBUG = config("DEBUG", default=True, cast=bool)
HOST = config("HOST", default="127.0.0.1")
PORT = config("PORT", default=8000, cast=int)

# Configure logging
logging.basicConfig(
    level=logging.INFO if not DEBUG else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager - DEMO MODE (no database required)"""
    
    logger.info("🚀 Starting Smart Civic Issue Reporting System v1.0.0 - DEMO MODE")
    logger.info("⚠️  Database connection skipped - some features will show mock data")
    
    # Skip database connection test
    logger.info("✅ Demo mode initialized - API documentation available")
    
    yield
    
    logger.info("🛑 Application shutdown")

# Create FastAPI app
app = FastAPI(
    title="Smart Civic Issue Reporting System - DEMO",
    description="""
    🏛️ **Smart Civic Issue Reporting System** - Demo Mode
    
    This is a demonstration version running without a database connection.
    You can explore the API documentation and see all available endpoints.
    
    ## Features Available in Demo Mode:
    - ✅ API Documentation (this page)
    - ✅ All endpoint definitions 
    - ✅ Request/response schemas
    - ✅ Machine Learning endpoints (with mock responses)
    - ⚠️  Authentication (mock responses)
    - ⚠️  Data persistence (temporary only)
    
    ## To Enable Full Features:
    1. Install PostgreSQL
    2. Create database: `civic_reporting`
    3. Run: `python main.py` (full version)
    
    ## Quick Start:
    - Try the ML endpoints with sample data
    - Explore the admin dashboard schema
    - Review authentication workflows
    
    **Status**: Demo Mode - Database connection skipped
    """,
    version="1.0.0-demo",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add demo status endpoint
@app.get("/", tags=["Demo"])
async def root():
    """Root endpoint - Demo mode status"""
    return {
        "message": "Smart Civic Issue Reporting System - Demo Mode",
        "status": "running",
        "mode": "demo",
        "database": "not_connected",
        "features": {
            "api_docs": "✅ Available at /docs",
            "ml_endpoints": "✅ Available with mock responses",
            "authentication": "⚠️ Mock responses only",
            "data_persistence": "❌ Requires database"
        },
        "next_steps": [
            "1. Install PostgreSQL",
            "2. Create database: civic_reporting", 
            "3. Run: python main.py (full version)"
        ]
    }

@app.get("/health", tags=["Demo"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "mode": "demo",
        "database": "not_required_in_demo",
        "timestamp": "2025-09-08T23:53:00Z"
    }

@app.get("/demo/mock-data", tags=["Demo"])
async def get_mock_data():
    """Get sample data for testing"""
    return {
        "sample_report": {
            "id": 1,
            "title": "Pothole on Main Street",
            "description": "Large pothole causing traffic issues",
            "category": "infrastructure",
            "severity": "medium",
            "status": "reported",
            "location": "123 Main Street"
        },
        "sample_user": {
            "id": 1,
            "username": "demo_user",
            "email": "demo@example.com",
            "role": "citizen"
        },
        "note": "This is mock data for demonstration purposes"
    }

# Include routes with modified error handling for demo mode
try:
    logger.info("Including authentication routes...")
    app.include_router(auth.router, prefix="/api/v1")
except Exception as e:
    logger.warning(f"Auth routes partially loaded (demo mode): {e}")

try:
    logger.info("Including reports routes...")
    app.include_router(reports.router, prefix="/api/v1")
except Exception as e:
    logger.warning(f"Reports routes partially loaded (demo mode): {e}")

try:
    logger.info("Including admin routes...")
    app.include_router(admin.router, prefix="/api/v1")
except Exception as e:
    logger.warning(f"Admin routes partially loaded (demo mode): {e}")

try:
    logger.info("Including notifications routes...")
    app.include_router(notifications.router, prefix="/api/v1")
except Exception as e:
    logger.warning(f"Notifications routes partially loaded (demo mode): {e}")

try:
    logger.info("Including issue types routes...")
    app.include_router(issue_types.router, prefix="/api/v1")
except Exception as e:
    logger.warning(f"Issue types routes partially loaded (demo mode): {e}")

# Include ML endpoints
try:
    from app.ml_endpoints import router as ml_router
    app.include_router(ml_router, prefix="/api/v1")
    logger.info("ML routes included successfully")
except Exception as e:
    logger.warning(f"ML routes not available: {e}")

# Static files (if directory exists)
try:
    if os.path.exists("uploads"):
        app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
        logger.info("Static file serving enabled")
except Exception as e:
    logger.info("Static file serving not configured")

# Global exception handler for demo mode
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle exceptions gracefully in demo mode"""
    if "database" in str(exc).lower() or "connection" in str(exc).lower():
        return JSONResponse(
            status_code=503,
            content={
                "error": "Database not available",
                "message": "This endpoint requires database connection",
                "demo_mode": True,
                "solution": "Install PostgreSQL and run full version"
            }
        )
    
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "demo_mode": True,
            "message": str(exc)
        }
    )

if __name__ == "__main__":
    print("🚀 Starting Smart Civic Issue Reporting System - DEMO MODE")
    print("=" * 60)
    print("📋 Demo Features:")
    print("✅ API Documentation: http://localhost:8000/docs")
    print("✅ Health Check: http://localhost:8000/health")
    print("✅ Mock Data: http://localhost:8000/demo/mock-data")
    print("⚠️  Database features disabled (requires PostgreSQL)")
    print("=" * 60)
    
    # Start server
    print(f"🌐 Server will start at: http://{HOST}:{PORT}")
    print("🚀 LAUNCHING SERVER...")
    print("=" * 60)
    
    uvicorn.run(
        "demo_main:app" if DEBUG else app,
        host=HOST,
        port=PORT,
        log_level="info" if not DEBUG else "debug",
        reload=False  # Disable reload to avoid import string warning
    )
