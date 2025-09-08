# PostgreSQL Setup Guide for Windows

## Quick PostgreSQL Setup for Smart Civic Issue Reporting System

### Option 1: Docker (Recommended - Easiest)

If you have Docker installed:

```powershell
# Start PostgreSQL with Docker
docker run --name civic-postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=civic_reporting -p 5432:5432 -d postgres:13

# Check if it's running
docker ps
```

### Option 2: Official PostgreSQL Installation

1. **Download PostgreSQL:**
   - Go to: https://www.postgresql.org/download/windows/
   - Download PostgreSQL 13+ installer
   - Run the installer with default settings
   - Remember the password you set for the 'postgres' user

2. **Add PostgreSQL to PATH:**
   ```powershell
   # Add to your PATH (adjust version number):
   $env:PATH += ";C:\Program Files\PostgreSQL\15\bin"
   ```

3. **Verify Installation:**
   ```powershell
   psql --version
   ```

### Option 3: Chocolatey (Package Manager)

If you have Chocolatey installed:

```powershell
# Install PostgreSQL via Chocolatey
choco install postgresql

# Start the service
net start postgresql-x64-13
```

## Create Database

Once PostgreSQL is running:

```powershell
# Connect to PostgreSQL (will prompt for password)
psql -U postgres

# In the PostgreSQL prompt, create the database:
CREATE DATABASE civic_reporting;

# Create a user for the app (optional but recommended):
CREATE USER civic_user WITH PASSWORD 'civic_password';
GRANT ALL PRIVILEGES ON DATABASE civic_reporting TO civic_user;

# Exit PostgreSQL
\q
```

## Update Environment Configuration

Create a `.env` file in your backend directory:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/civic_reporting

# Optional: Custom user
# DATABASE_URL=postgresql://civic_user:civic_password@localhost:5432/civic_reporting

# Application Settings
DEBUG=true
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here
```

## Test Database Connection

```powershell
# Test connection (from backend directory)
python -c "
import psycopg2
try:
    conn = psycopg2.connect('postgresql://postgres:password@localhost:5432/civic_reporting')
    print('✅ Database connection successful!')
    conn.close()
except Exception as e:
    print(f'❌ Connection failed: {e}')
"
```

## Run Database Migrations

```powershell
# From backend directory
cd backend
alembic upgrade head
```

## Start the Backend

```powershell
# From backend directory
python main.py

# Or for development with auto-reload:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Access the Application

- **API Documentation**: http://localhost:8000/docs
- **Alternative docs**: http://localhost:8000/redoc
- **Health check**: http://localhost:8000/health

## Troubleshooting

### If PostgreSQL won't start:
```powershell
# Check Windows services
Get-Service -Name postgresql*

# Start the service if stopped
Start-Service postgresql-x64-*
```

### If database connection fails:
1. Check PostgreSQL is running: `Get-Service -Name postgresql*`
2. Verify port 5432 is open: `netstat -an | findstr 5432`
3. Check password and database name in connection string
4. Try connecting manually: `psql -U postgres -d civic_reporting`

### Quick Docker Alternative:
If PostgreSQL installation is problematic, use Docker:
```powershell
# Install Docker Desktop for Windows first, then:
docker run --name civic-postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=civic_reporting -p 5432:5432 -d postgres:13
```
