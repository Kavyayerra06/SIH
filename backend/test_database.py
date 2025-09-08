# Database Connection Tester for Smart Civic Issue Reporting System

import os
import sys
from typing import Optional

def test_psycopg2_import():
    """Test if psycopg2 is available"""
    try:
        import psycopg2
        print("✅ psycopg2 library: Available")
        return True
    except ImportError:
        print("❌ psycopg2 library: Not installed")
        print("   Run: pip install psycopg2-binary")
        return False

def test_database_connection(database_url: Optional[str] = None):
    """Test database connection"""
    if not test_psycopg2_import():
        return False
    
    import psycopg2
    from psycopg2 import sql
    
    # Default connection string
    if not database_url:
        database_url = "postgresql://postgres:password@localhost:5432/civic_reporting"
    
    print(f"\n🔌 Testing connection to: {database_url}")
    
    try:
        # Test connection
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()
        
        # Test basic query
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"✅ Database connection: SUCCESS")
        print(f"   PostgreSQL version: {version}")
        
        # Test database exists
        cursor.execute("SELECT current_database();")
        db_name = cursor.fetchone()[0]
        print(f"   Connected to database: {db_name}")
        
        # Test basic table creation (won't actually create, just test syntax)
        try:
            cursor.execute("SELECT 1;")
            print("✅ Basic queries: Working")
        except Exception as e:
            print(f"⚠️ Query test failed: {e}")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.OperationalError as e:
        print(f"❌ Database connection: FAILED")
        error_msg = str(e).strip()
        
        if "connection refused" in error_msg.lower():
            print("   Issue: PostgreSQL server is not running")
            print("   Solution: Start PostgreSQL service")
            print("   Command: Start-Service postgresql-x64-*")
            
        elif "authentication failed" in error_msg.lower():
            print("   Issue: Wrong username or password")
            print("   Solution: Check your credentials")
            print("   Default: username=postgres, password=<what you set during install>")
            
        elif "database" in error_msg.lower() and "does not exist" in error_msg.lower():
            print("   Issue: Database 'civic_reporting' does not exist")
            print("   Solution: Create the database")
            print("   Command: CREATE DATABASE civic_reporting;")
            
        else:
            print(f"   Error details: {error_msg}")
            
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_environment_file():
    """Test if .env file exists and is configured"""
    env_file = ".env"
    
    if os.path.exists(env_file):
        print(f"✅ Environment file: Found ({env_file})")
        
        with open(env_file, 'r') as f:
            content = f.read()
            
        if "DATABASE_URL" in content:
            print("✅ DATABASE_URL: Configured")
            # Extract DATABASE_URL
            for line in content.split('\n'):
                if line.startswith('DATABASE_URL='):
                    url = line.split('=', 1)[1].strip()
                    print(f"   URL: {url}")
                    return url
        else:
            print("⚠️ DATABASE_URL: Not found in .env file")
            
    else:
        print(f"⚠️ Environment file: Not found ({env_file})")
        print("   Creating sample .env file...")
        
        sample_env = """# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/civic_reporting

# Application Settings
DEBUG=true
SECRET_KEY=dev-secret-key-change-in-production
JWT_SECRET_KEY=dev-jwt-secret-change-in-production
"""
        
        with open(env_file, 'w') as f:
            f.write(sample_env)
            
        print("✅ Created sample .env file - please update with your credentials")
        
    return None

def check_postgresql_service():
    """Check if PostgreSQL service is running (Windows)"""
    try:
        import subprocess
        result = subprocess.run(
            ["powershell", "-Command", "Get-Service -Name postgresql*"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0 and result.stdout.strip():
            print("✅ PostgreSQL service: Found")
            if "Running" in result.stdout:
                print("✅ PostgreSQL status: Running")
                return True
            else:
                print("❌ PostgreSQL status: Not running")
                print("   Solution: Start-Service postgresql-x64-*")
                return False
        else:
            print("❌ PostgreSQL service: Not found")
            print("   Solution: Install PostgreSQL")
            return False
            
    except Exception as e:
        print(f"⚠️ Could not check service status: {e}")
        return None

def main():
    """Main database testing function"""
    print("🧪 Database Connection Tester")
    print("=" * 50)
    
    # Step 1: Check PostgreSQL service
    print("\n1. Checking PostgreSQL Service...")
    service_status = check_postgresql_service()
    
    # Step 2: Check environment configuration
    print("\n2. Checking Environment Configuration...")
    database_url = test_environment_file()
    
    # Step 3: Test database connection
    print("\n3. Testing Database Connection...")
    if service_status is not False:  # Skip if service is definitely not running
        connection_success = test_database_connection(database_url)
    else:
        print("⏭️ Skipping connection test - service not running")
        connection_success = False
    
    # Summary
    print("\n" + "=" * 50)
    if connection_success:
        print("🎉 DATABASE SETUP: COMPLETE")
        print("\n📋 Next steps:")
        print("1. cd backend")
        print("2. python main.py")
        print("3. Open: http://localhost:8000/docs")
    else:
        print("❌ DATABASE SETUP: INCOMPLETE")
        print("\n📋 Next steps:")
        
        if service_status == False:
            print("1. Install PostgreSQL from: https://www.postgresql.org/download/windows/")
            print("2. Start PostgreSQL service")
            print("3. Run this test again")
        elif "does not exist" in str(connection_success):
            print("1. Create database: createdb civic_reporting")
            print("2. Run this test again")
        else:
            print("1. Check PostgreSQL installation")
            print("2. Verify credentials in .env file")
            print("3. Run this test again")

if __name__ == "__main__":
    main()
