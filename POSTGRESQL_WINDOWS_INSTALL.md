# Step-by-Step PostgreSQL Installation for Windows

## Quick Start Guide

### Step 1: Download PostgreSQL

1. **Go to**: https://www.postgresql.org/download/windows/
2. **Click**: "Download the installer"
3. **Choose**: PostgreSQL 15.x (latest stable version)
4. **Download**: The Windows x86-64 installer

### Step 2: Install PostgreSQL

1. **Run** the downloaded `.exe` file as Administrator
2. **Installation Wizard**:
   - Click "Next" through welcome screens
   - **Installation Directory**: Leave default (`C:\Program Files\PostgreSQL\15\`)
   - **Components**: Select all (PostgreSQL Server, pgAdmin 4, Stack Builder, Command Line Tools)
   - **Data Directory**: Leave default
   - **Password**: Set a password for the `postgres` user (remember this!)
     - Suggested: `password` (for development)
   - **Port**: Leave default `5432`
   - **Locale**: Leave default
   - Click "Next" and "Install"

### Step 3: Verify Installation

1. **Open PowerShell as Administrator**
2. **Add PostgreSQL to PATH**:
   ```powershell
   # Add PostgreSQL bin directory to PATH
   $env:PATH += ";C:\Program Files\PostgreSQL\15\bin"
   
   # Make it permanent (run this once)
   [Environment]::SetEnvironmentVariable("PATH", $env:PATH, [System.EnvironmentVariableTarget]::Machine)
   ```

3. **Test PostgreSQL**:
   ```powershell
   # Check version
   psql --version
   
   # Should output something like: psql (PostgreSQL) 15.x
   ```

### Step 4: Create Database

```powershell
# Connect to PostgreSQL (will prompt for password)
psql -U postgres

# You'll see a prompt like: postgres=#
# Now run these commands:

CREATE DATABASE civic_reporting;
CREATE USER civic_user WITH PASSWORD 'civic_password';
GRANT ALL PRIVILEGES ON DATABASE civic_reporting TO civic_user;

# List databases to verify
\l

# Exit PostgreSQL
\q
```

### Step 5: Create Environment File

Create `.env` file in your `backend` directory:

```env
# Database Configuration  
DATABASE_URL=postgresql://postgres:password@localhost:5432/civic_reporting

# Application Settings
DEBUG=true
SECRET_KEY=dev-secret-key-change-in-production
JWT_SECRET_KEY=dev-jwt-secret-change-in-production

# Optional: Use custom user instead
# DATABASE_URL=postgresql://civic_user:civic_password@localhost:5432/civic_reporting
```

### Step 6: Test Connection

Run our database test script:

```powershell
cd backend
python test_database.py
```

### Step 7: Start Your Backend

```powershell
cd backend
python main.py
```

## Alternative: Portable PostgreSQL

If installation fails, try portable version:

1. **Download**: https://www.enterprisedb.com/download-postgresql-binaries
2. **Extract** to `C:\PostgreSQL\`
3. **Initialize** database:
   ```powershell
   cd C:\PostgreSQL\bin
   .\initdb.exe -D C:\PostgreSQL\data
   .\pg_ctl.exe -D C:\PostgreSQL\data -l logfile start
   ```

## Troubleshooting

### PostgreSQL won't start:
```powershell
# Check if service is running
Get-Service -Name postgresql*

# If not running, start it:
Start-Service postgresql-x64-15
```

### Can't connect:
```powershell
# Check if PostgreSQL is listening on port 5432
netstat -an | findstr 5432

# If not, check PostgreSQL configuration
# File: C:\Program Files\PostgreSQL\15\data\postgresql.conf
```

### Forgot postgres password:
1. Stop PostgreSQL service
2. Edit `pg_hba.conf` file 
3. Change authentication method to `trust` temporarily
4. Restart service and reset password

## Next Steps After Installation

1. ✅ PostgreSQL installed and running
2. ✅ Database `civic_reporting` created  
3. ✅ Environment file configured
4. ✅ Database connection tested
5. 🚀 **Start your backend**: `python main.py`
6. 🌐 **Access API docs**: http://localhost:8000/docs

---

**Need help?** The installation should take about 10-15 minutes total.
