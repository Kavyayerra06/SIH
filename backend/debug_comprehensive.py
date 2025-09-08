#!/usr/bin/env python3
"""
Comprehensive Error Debug Report
Smart Civic Issue Reporting System
"""

import os
import sys
import importlib
import traceback

print("=" * 60)
print("🔧 COMPREHENSIVE ERROR DEBUG REPORT")
print("=" * 60)

# 1. Python Environment Check
print("\n1. PYTHON ENVIRONMENT:")
print(f"   Python Version: {sys.version}")
print(f"   Python Path: {sys.executable}")
print(f"   Working Directory: {os.getcwd()}")

# 2. Package Availability Check
print("\n2. REQUIRED PACKAGES:")
required_packages = {
    'fastapi': 'FastAPI web framework',
    'uvicorn': 'ASGI server',
    'sqlalchemy': 'Database ORM',
    'psycopg2': 'PostgreSQL adapter',
    'pydantic': 'Data validation',
    'jose': 'JWT tokens',
    'passlib': 'Password hashing',
    'multipart': 'File uploads',
    'aiofiles': 'Async file operations',
    'tensorflow': 'Machine learning',
    'sklearn': 'ML algorithms',
    'cv2': 'Computer vision',
    'librosa': 'Audio processing',
    'nltk': 'Natural language processing'
}

missing_packages = []
for package, description in required_packages.items():
    try:
        __import__(package)
        print(f"   ✅ {package:<20} - {description}")
    except ImportError as e:
        print(f"   ❌ {package:<20} - {description} (ERROR: {e})")
        missing_packages.append(package)

# 3. Backend Module Tests
print("\n3. BACKEND MODULE TESTS:")
backend_modules = [
    ('app.models', 'Database models'),
    ('app.database', 'Database connection'),
    ('app.auth', 'Authentication'),
    ('app.schemas', 'Data schemas'),
    ('app.file_handler', 'File operations'),
    ('app.ml_endpoints', 'ML endpoints'),
    ('app.routes.admin', 'Admin routes'),
    ('app.routes.auth', 'Auth routes'),
    ('app.routes.issue_types', 'Issue type routes'),
    ('app.routes.notifications', 'Notification routes'),
    ('app.routes.reports', 'Report routes')
]

module_errors = []
for module_name, description in backend_modules:
    try:
        importlib.import_module(module_name)
        print(f"   ✅ {module_name:<25} - {description}")
    except Exception as e:
        print(f"   ❌ {module_name:<25} - {description}")
        print(f"      Error: {str(e)}")
        module_errors.append((module_name, str(e)))

# 4. ML Models Test
print("\n4. ML MODELS TEST:")
ml_modules = [
    ('ml_models.models.text_classifier', 'Text classification'),
    ('ml_models.models.image_classifier', 'Image classification'),  
    ('ml_models.models.audio_classifier', 'Audio classification'),
    ('ml_models.utils.ml_integration', 'ML integration utils')
]

sys.path.append('..')  # Add parent directory to path

for module_name, description in ml_modules:
    try:
        importlib.import_module(module_name)
        print(f"   ✅ {module_name:<35} - {description}")
    except Exception as e:
        print(f"   ❌ {module_name:<35} - {description}")
        print(f"      Error: {str(e)}")

# 5. Configuration Check
print("\n5. CONFIGURATION CHECK:")
config_files = ['.env', '.env.example', 'main.py', 'demo_main.py']
for config_file in config_files:
    if os.path.exists(config_file):
        print(f"   ✅ {config_file} - Found")
    else:
        print(f"   ❌ {config_file} - Missing")

# 6. Database Connection Test
print("\n6. DATABASE CONNECTION TEST:")
try:
    from app.database import get_database_url, test_database_connection
    db_url = get_database_url()
    if db_url:
        print(f"   ✅ Database URL configured")
        print(f"   🔗 URL: {db_url[:50]}...")
        
        # Try to test connection if function exists
        try:
            connection_test = test_database_connection()
            if connection_test:
                print("   ✅ Database connection successful")
            else:
                print("   ⚠️ Database connection test inconclusive")
        except Exception as e:
            print(f"   ❌ Database connection failed: {e}")
    else:
        print("   ❌ Database URL not configured")
except Exception as e:
    print(f"   ❌ Database configuration error: {e}")

# 7. Summary
print("\n" + "=" * 60)
print("📊 SUMMARY:")
print("=" * 60)

if missing_packages:
    print(f"❌ Missing Packages ({len(missing_packages)}): {', '.join(missing_packages)}")
    print("   Run: pip install " + " ".join(missing_packages))

if module_errors:
    print(f"❌ Module Import Errors ({len(module_errors)}):")
    for module, error in module_errors:
        print(f"   • {module}: {error}")

if not missing_packages and not module_errors:
    print("✅ All systems appear to be working correctly!")
    print("\n🚀 Ready to launch:")
    print("   python main.py          # Full system with database")
    print("   python demo_main.py     # Demo mode (no database)")
else:
    print(f"\n🔧 Found {len(missing_packages) + len(module_errors)} issues that need attention")

print("\n" + "=" * 60)
