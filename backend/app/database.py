"""
Database configuration and connection setup for Smart Civic Issue Reporting System
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import logging

# Optional configuration management
try:
    from decouple import config
except ImportError:
    # Fallback to environment variables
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

# Database URL from environment variables
DATABASE_URL = config("DATABASE_URL", default="postgresql://username:password@localhost:5432/civic_reporting")

# Create database engine
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=30,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=config("DEBUG", default=False, cast=bool)
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()

# Dependency to get database session
def get_db():
    """
    Database session dependency for FastAPI endpoints
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logging.error(f"Database session error: {e}")
        db.rollback()
        raise
    finally:
        db.close()

# Database connection test
def test_connection():
    """
    Test database connection
    """
    try:
        with engine.connect() as connection:
            result = connection.execute("SELECT 1")
            logging.info("Database connection successful")
            return True
    except Exception as e:
        logging.error(f"Database connection failed: {e}")
        return False

def get_database_url():
    """
    Get the current database URL
    """
    return DATABASE_URL

def test_database_connection():
    """
    Test database connection with detailed error handling
    """
    try:
        # Test basic connection
        with engine.connect() as connection:
            result = connection.execute("SELECT 1")
            row = result.fetchone()
            if row and row[0] == 1:
                logging.info("Database connection test successful")
                return True
            else:
                logging.error("Database connection test returned unexpected result")
                return False
    except Exception as e:
        logging.error(f"Database connection test failed: {e}")
        return False
