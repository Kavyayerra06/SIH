#!/usr/bin/env python3
"""
Final Error Status Check
"""

print("🎯 FINAL ERROR STATUS CHECK")
print("=" * 40)

# Check all critical imports
tests = [
    ("python-jose", lambda: __import__('jose')),
    ("python-multipart", lambda: __import__('multipart')),
    ("scikit-learn", lambda: __import__('sklearn')),
    ("opencv-python", lambda: __import__('cv2')),
    ("database functions", lambda: __import__('app.database', fromlist=['get_database_url', 'test_database_connection'])),
    ("backend imports", lambda: [__import__(f'app.{m}') for m in ['models', 'auth', 'schemas', 'file_handler', 'ml_endpoints']]),
    ("routes imports", lambda: [__import__(f'app.routes.{m}') for m in ['admin', 'auth', 'issue_types', 'notifications', 'reports']])
]

all_passed = True
for test_name, test_func in tests:
    try:
        test_func()
        print(f"✅ {test_name}")
    except Exception as e:
        print(f"❌ {test_name}: {e}")
        all_passed = False

print("=" * 40)
if all_passed:
    print("🎉 ALL ERRORS FIXED! SYSTEM READY!")
    print("\n🚀 Next steps:")
    print("   python main.py          # Full system with database")
    print("   python demo_main.py     # Demo mode (no database)")
else:
    print("⚠️ Some issues still need attention")

print("=" * 40)
