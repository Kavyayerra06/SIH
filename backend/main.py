"""
Main FastAPI application for Smart Civic Issue Reporting System
"""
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

# Import routes
from app.routes import auth, reports, admin, notifications, issue_types
from app.database import test_connection
from app.auth import HTTPException as AuthHTTPException

# Configure logging first
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Import ML endpoints
try:
    from app.ml_endpoints import include_ml_routes
    ML_AVAILABLE = True
except ImportError as e:
    logger.warning(f"ML endpoints not available: {e}")
    ML_AVAILABLE = False

# Application configuration
APP_NAME = config("APP_NAME", default="Smart Civic Issue Reporting System")
APP_VERSION = config("APP_VERSION", default="1.0.0")
DEBUG = config("DEBUG", default=False, cast=bool)
CORS_ORIGINS = config("CORS_ORIGINS", default="*").split(",")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info(f"Starting {APP_NAME} v{APP_VERSION}")
    
    # Test database connection
    if not test_connection():
        logger.error("Failed to connect to database")
        raise Exception("Database connection failed")
    
    logger.info("Database connection successful")
    
    # Initialize ML models if available
    if ML_AVAILABLE:
        try:
            from app.ml_endpoints import ml_router
            logger.info("ML functionality is available")
        except Exception as e:
            logger.warning(f"ML initialization failed: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")


# Create FastAPI application
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="""
    Smart Civic Issue Reporting System API
    
    This API allows citizens to report civic issues like potholes, broken streetlights,
    garbage collection problems, and other municipal concerns. City administrators can
    manage, assign, and track these reports through completion.
    
    ## Features
    - User authentication and authorization
    - Civic issue reporting with photos and voice recordings
    - Geospatial location tracking
    - Status tracking and updates
    - Admin dashboard for management
    - Real-time notifications
    - Department assignment and workflow
    """,
    docs_url="/docs" if DEBUG else None,
    redoc_url="/redoc" if DEBUG else None,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Mount static files for uploaded content
try:
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
except Exception as e:
    logger.warning(f"Could not mount uploads directory: {e}")


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with structured response"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "status_code": exc.status_code,
            "path": str(request.url.path)
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}")
    
    if DEBUG:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": str(exc),
                "status_code": 500,
                "path": str(request.url.path)
            }
        )
    else:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "Internal server error",
                "status_code": 500,
                "path": str(request.url.path)
            }
        )


# Health check endpoints
@app.get("/health", tags=["Health"])
async def health_check():
    """Basic health check endpoint"""
    return {
        "status": "healthy",
        "app_name": APP_NAME,
        "version": APP_VERSION,
        "debug": DEBUG
    }


@app.get("/health/db", tags=["Health"])
async def database_health_check():
    """Database health check endpoint"""
    if test_connection():
        return {"status": "healthy", "database": "connected"}
    else:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed"
        )


# API Information
@app.get("/", tags=["Root"])
async def root():
    """API root endpoint with basic information"""
    return {
        "app_name": APP_NAME,
        "version": APP_VERSION,
        "description": "Smart Civic Issue Reporting System API",
        "docs_url": "/docs" if DEBUG else "Documentation not available in production",
        "health_check": "/health"
    }


# Include routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(notifications.router, prefix="/api/v1")
app.include_router(issue_types.router, prefix="/api/v1")

# Include ML routes if available
if ML_AVAILABLE:
    try:
        include_ml_routes(app)
        logger.info("ML routes included successfully")
    except Exception as e:
        logger.error(f"Failed to include ML routes: {e}")


# Middleware for logging requests (optional)
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests"""
    start_time = time.time()
    
    # Process request
    response = await call_next(request)
    
    # Log request details
    process_time = time.time() - start_time
    logger.info(
        f"{request.method} {request.url.path} - "
        f"Status: {response.status_code} - "
        f"Time: {process_time:.4f}s"
    )
    
    return response


if __name__ == "__main__":
    import time
    
    # Run the application
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=DEBUG,
        log_level="info" if DEBUG else "warning"
    )
