# Quick Setup Script for Smart Civic Issue Reporting System

Write-Host "🚀 Smart Civic Issue Reporting System - Quick Setup" -ForegroundColor Green
Write-Host "=========================================================" -ForegroundColor Green

# Function to check if running as administrator
function Test-Administrator {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

# Check if running as administrator
if (-not (Test-Administrator)) {
    Write-Host "❌ This script needs to run as Administrator" -ForegroundColor Red
    Write-Host "   Right-click PowerShell and 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

Write-Host "`n1. Checking PostgreSQL Installation..." -ForegroundColor Cyan

# Check if PostgreSQL is installed
$pgService = Get-Service -Name postgresql* -ErrorAction SilentlyContinue

if ($pgService) {
    Write-Host "✅ PostgreSQL service found: $($pgService.Name)" -ForegroundColor Green
    
    if ($pgService.Status -eq "Running") {
        Write-Host "✅ PostgreSQL is running" -ForegroundColor Green
    } else {
        Write-Host "⚠️ PostgreSQL is installed but not running" -ForegroundColor Yellow
        Write-Host "   Starting PostgreSQL..." -ForegroundColor Cyan
        Start-Service $pgService.Name
        Write-Host "✅ PostgreSQL started" -ForegroundColor Green
    }
} else {
    Write-Host "❌ PostgreSQL not found" -ForegroundColor Red
    Write-Host "`n📋 Installation required:" -ForegroundColor Yellow
    Write-Host "1. Go to: https://www.postgresql.org/download/windows/" -ForegroundColor White
    Write-Host "2. Download PostgreSQL 15+ installer" -ForegroundColor White
    Write-Host "3. Run installer with default settings" -ForegroundColor White
    Write-Host "4. Remember the 'postgres' user password" -ForegroundColor White
    Write-Host "5. Run this script again" -ForegroundColor White
    
    $response = Read-Host "`nWould you like to open the download page? (y/n)"
    if ($response -eq 'y' -or $response -eq 'Y') {
        Start-Process "https://www.postgresql.org/download/windows/"
    }
    exit 1
}

Write-Host "`n2. Adding PostgreSQL to PATH..." -ForegroundColor Cyan

# Add PostgreSQL to PATH if not already there
$possiblePaths = @(
    "C:\Program Files\PostgreSQL\15\bin",
    "C:\Program Files\PostgreSQL\14\bin",
    "C:\Program Files\PostgreSQL\13\bin",
    "C:\Program Files\PostgreSQL\16\bin"
)

$pgPath = $null
foreach ($path in $possiblePaths) {
    if (Test-Path $path) {
        $pgPath = $path
        break
    }
}

if ($pgPath) {
    $currentPath = [Environment]::GetEnvironmentVariable("PATH", [System.EnvironmentVariableTarget]::User)
    if ($currentPath -notlike "*$pgPath*") {
        [Environment]::SetEnvironmentVariable("PATH", "$currentPath;$pgPath", [System.EnvironmentVariableTarget]::User)
        $env:PATH += ";$pgPath"
        Write-Host "✅ PostgreSQL added to PATH ($pgPath)" -ForegroundColor Green
    } else {
        Write-Host "✅ PostgreSQL already in PATH" -ForegroundColor Green
    }
} else {
    Write-Host "⚠️ PostgreSQL bin directory not found at expected locations" -ForegroundColor Yellow
    Write-Host "   Checking common installation paths..." -ForegroundColor Yellow
}

Write-Host "`n3. Testing Database Connection..." -ForegroundColor Cyan

# Test if we can connect to PostgreSQL
try {
    $psqlTest = Get-Command psql -ErrorAction SilentlyContinue
    if ($psqlTest) {
        $testConnection = & psql -U postgres -c "SELECT version();" -t 2>$null
        if ($LASTEXITCODE -eq 0 -and $testConnection) {
            Write-Host "✅ Database connection successful" -ForegroundColor Green
        } else {
            Write-Host "⚠️ Could not connect to database" -ForegroundColor Yellow
            Write-Host "   You may need to set up the postgres user password" -ForegroundColor Yellow
        }
    } else {
        Write-Host "⚠️ psql command not found in PATH" -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠️ Error testing database connection: $($_.Exception.Message)" -ForegroundColor Yellow
    Write-Host "   You may need to restart PowerShell or add PostgreSQL to PATH" -ForegroundColor Yellow
}

Write-Host "`n4. Creating Database..." -ForegroundColor Cyan

# Check if psql is available first
if (-not (Get-Command psql -ErrorAction SilentlyContinue)) {
    Write-Host "❌ psql command not found. Please ensure PostgreSQL is installed and in PATH." -ForegroundColor Red
    Write-Host "   Try restarting PowerShell as Administrator after PostgreSQL installation." -ForegroundColor Yellow
    exit 1
}

$dbPassword = Read-Host "Enter the 'postgres' user password (set during PostgreSQL installation)" -AsSecureString
$plainPassword = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($dbPassword))

# Set PGPASSWORD environment variable for this session
$env:PGPASSWORD = $plainPassword

try {
    # Test connection first
    $testResult = & psql -U postgres -c "SELECT 1;" -t 2>$null
    if ($LASTEXITCODE -eq 0 -and $testResult) {
        Write-Host "✅ Authentication successful" -ForegroundColor Green
        
        # Create database
        $createDbOutput = & psql -U postgres -c "CREATE DATABASE civic_reporting;" 2>&1 | Out-String
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ Database 'civic_reporting' created" -ForegroundColor Green
        } else {
            # Check if database already exists or if there's another error
            if ($createDbOutput -match "already exists") {
                Write-Host "✅ Database 'civic_reporting' already exists" -ForegroundColor Green
            } else {
                Write-Host "❌ Failed to create database: $createDbOutput" -ForegroundColor Red
            }
        }
        
        # Create user
        $createUserOutput = & psql -U postgres -c "CREATE USER civic_user WITH PASSWORD 'civic_password';" 2>&1 | Out-String
        $grantPrivsOutput = & psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE civic_reporting TO civic_user;" 2>&1 | Out-String
        
        if ($LASTEXITCODE -eq 0 -or $createUserOutput -match "already exists") {
            Write-Host "✅ User 'civic_user' created with privileges" -ForegroundColor Green
            if ($grantPrivsOutput -match "GRANT") {
                Write-Host "✅ Privileges granted successfully" -ForegroundColor Green
            }
        } else {
            Write-Host "⚠️ User creation may have failed: $createUserOutput" -ForegroundColor Yellow
        }
        
    } else {
        Write-Host "❌ Authentication failed - check password" -ForegroundColor Red
        Write-Host "   Make sure you're using the correct postgres user password" -ForegroundColor Yellow
        exit 1
    }
} catch {
    Write-Host "❌ Database setup failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
} finally {
    # Clear password from environment
    Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
}

Write-Host "`n5. Updating Environment Configuration..." -ForegroundColor Cyan

# Update .env file with correct credentials
$envContent = @"
# Database Configuration
DATABASE_URL=postgresql://postgres:$plainPassword@localhost:5432/civic_reporting

# Alternative user (if preferred):
# DATABASE_URL=postgresql://civic_user:civic_password@localhost:5432/civic_reporting

# Application Settings
DEBUG=true
SECRET_KEY=dev-secret-key-change-in-production-$(Get-Random)
JWT_SECRET_KEY=dev-jwt-secret-change-in-production-$(Get-Random)

# Server Configuration
HOST=0.0.0.0
PORT=8000
"@

$envContent | Out-File -FilePath ".env" -Encoding UTF8
Write-Host "✅ Environment file updated with credentials" -ForegroundColor Green

Write-Host "`n6. Testing Complete Setup..." -ForegroundColor Cyan

# Test if the test script exists
if (Test-Path "test_database.py") {
    try {
        python test_database.py
    } catch {
        Write-Host "⚠️ Database test failed: $($_.Exception.Message)" -ForegroundColor Yellow
        Write-Host "   You can run 'python test_database.py' manually later" -ForegroundColor Yellow
    }
} else {
    Write-Host "⚠️ test_database.py not found - skipping database test" -ForegroundColor Yellow
}

Write-Host "`n=========================================================" -ForegroundColor Green
Write-Host "🎉 Setup Complete! Ready to launch your backend!" -ForegroundColor Green
Write-Host "`n📋 Next commands:" -ForegroundColor Yellow
Write-Host "   python main.py" -ForegroundColor White
Write-Host "   # Then open: http://localhost:8000/docs" -ForegroundColor White
Write-Host "`n🔧 Troubleshooting:" -ForegroundColor Yellow
Write-Host "   python test_database.py    # Test database connection" -ForegroundColor White
Write-Host "   python test_backend.py     # Test backend components" -ForegroundColor White
