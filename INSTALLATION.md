# Smart Civic Issue Reporting System - Installation Guide

## Overview

This project provides multiple requirements files for different installation scenarios:

- `requirements.txt` - **Complete installation** with all features
- `requirements-minimal.txt` - **Minimal backend** only (no ML features)
- `requirements-dev.txt` - **Development tools** and testing framework
- `requirements-production.txt` - **Production deployment** dependencies

## Installation Options

### 1. Complete Installation (Recommended)

Installs all features including ML models, spatial database support, and production tools:

```bash
pip install -r requirements.txt
```

**Features Included:**
- ✅ Full Backend API (FastAPI)
- ✅ Machine Learning Models (TensorFlow, PyTorch)
- ✅ Spatial Database Support (PostGIS)
- ✅ Authentication & Security
- ✅ File Upload & Processing
- ✅ Background Tasks
- ✅ Development Tools

**System Requirements:**
- Python 3.11+
- 8GB+ RAM
- 2GB+ Disk Space
- PostgreSQL 12+ (with PostGIS for spatial features)

### 2. Minimal Installation (Backend Only)

For basic backend functionality without ML features:

```bash
pip install -r requirements-minimal.txt
```

**Features Included:**
- ✅ Basic Backend API
- ✅ Database Integration
- ✅ File Upload
- ❌ Machine Learning Models
- ❌ Advanced Spatial Features
- ❌ Background Tasks

**System Requirements:**
- Python 3.11+
- 2GB+ RAM
- 500MB+ Disk Space
- PostgreSQL 12+

### 3. Development Installation

For developers working on the codebase:

```bash
# Install core dependencies
pip install -r requirements.txt

# Add development tools
pip install -r requirements-dev.txt
```

**Additional Tools:**
- pytest (testing framework)
- black (code formatting)
- flake8 (linting)
- psutil (profiling)

### 4. Production Installation

For production deployment:

```bash
# Install core dependencies
pip install -r requirements.txt

# Add production tools
pip install -r requirements-production.txt
```

**Additional Features:**
- gunicorn (production server)
- prometheus-client (monitoring)
- slowapi (rate limiting)
- celery & redis (background tasks)

## Step-by-Step Installation

### Prerequisites

1. **Python 3.11+**
   ```bash
   python --version  # Should be 3.11 or higher
   ```

2. **PostgreSQL Database**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install postgresql postgresql-contrib

   # macOS
   brew install postgresql

   # Windows
   # Download from https://www.postgresql.org/download/windows/
   ```

3. **PostGIS (for spatial features)**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install postgis postgresql-12-postgis-3

   # macOS
   brew install postgis

   # Windows
   # Install via PostgreSQL Stack Builder
   ```

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd waste_segregation
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/macOS
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   # Choose one of the installation options above
   pip install -r requirements.txt
   ```

4. **Set up database**
   ```bash
   # Create database
   createdb civic_reporting
   
   # Enable PostGIS (optional)
   psql civic_reporting -c "CREATE EXTENSION postgis;"
   ```

5. **Configure environment**
   ```bash
   # Copy example environment file
   cp .env.example .env
   
   # Edit .env file with your database credentials
   ```

6. **Initialize database**
   ```bash
   cd backend
   alembic upgrade head
   ```

7. **Run the application**
   ```bash
   # Development
   uvicorn main:app --reload
   
   # Production
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

## Optional Features

The system is designed to work gracefully without optional dependencies:

### Without python-decouple
- Uses `os.getenv()` for environment variables

### Without python-jose & passlib
- Basic authentication without JWT tokens
- Simple password hashing fallbacks

### Without geoalchemy2
- Location data stored as strings instead of spatial objects
- Basic distance calculations using coordinates

### Without ML libraries
- Disables AI-powered issue classification
- Manual categorization workflows remain functional

### Without celery & redis
- Synchronous processing instead of background tasks
- Direct email sending instead of queued

## Verification

Test your installation:

```bash
# Backend API test
python -c "
import fastapi, uvicorn, sqlalchemy
print('✅ Backend dependencies OK')
"

# ML features test (if installed)
python -c "
try:
    import tensorflow, torch, sklearn
    print('✅ ML dependencies OK')
except ImportError:
    print('❌ ML dependencies not installed (optional)')
"

# Database test
python -c "
import psycopg2
print('✅ Database connectivity OK')
"
```

## Troubleshooting

### Common Issues

1. **TensorFlow installation fails**
   ```bash
   # Try CPU-only version
   pip install tensorflow-cpu instead of tensorflow
   ```

2. **PostGIS/geoalchemy2 issues**
   ```bash
   # Install without spatial features
   pip install -r requirements-minimal.txt
   ```

3. **Memory issues during ML installation**
   ```bash
   # Install packages one by one
   pip install --no-cache-dir tensorflow
   pip install --no-cache-dir torch
   ```

4. **Windows compilation errors**
   ```bash
   # Install Visual Studio Build Tools
   # Or use pre-compiled wheels
   pip install --only-binary=all <package-name>
   ```

## Docker Installation (Alternative)

If you prefer containerized deployment:

```bash
# Build image
docker build -t civic-reporting .

# Run container
docker run -p 8000:8000 civic-reporting
```

## Support

For installation issues:

1. Check system requirements
2. Ensure Python 3.11+
3. Try minimal installation first
4. Check logs for specific error messages
5. Refer to individual package documentation

---

**Next Steps:**
- Configure your `.env` file
- Set up your PostgreSQL database
- Run the application with `uvicorn main:app --reload`
- Access the API documentation at `http://localhost:8000/docs`
