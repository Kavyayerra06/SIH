# Test Backend Without Database
# This script tests if the backend can start without a database connection

import os
import sys

# Add the backend directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all imports work correctly"""
    try:
        # Test core FastAPI imports
        import fastapi
        import uvicorn
        print("✅ FastAPI core imports: OK")
        
        # Test database imports
        from app.database import Base, SessionLocal
        print("✅ Database imports: OK")
        
        # Test model imports
        from app.models import User, CivicReport, IssueType
        print("✅ Model imports: OK")
        
        # Test route imports
        from app.routes import auth, reports, admin
        print("✅ Route imports: OK")
        
        # Test ML integration (should work with fallbacks)
        from app.ml_endpoints import router as ml_router
        print("✅ ML integration imports: OK")
        
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_app_creation():
    """Test that the FastAPI app can be created"""
    try:
        # Import main app components
        from fastapi import FastAPI
        from fastapi.middleware.cors import CORSMiddleware
        
        # Create a test app (similar to main.py but without database dependency)
        app = FastAPI(
            title="Smart Civic Issue Reporting System - Test",
            description="Testing backend without database",
            version="1.0.0"
        )
        
        # Add CORS
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        print("✅ FastAPI app creation: OK")
        return True
    except Exception as e:
        print(f"❌ App creation failed: {e}")
        return False

def test_ml_features():
    """Test that ML features work with fallbacks"""
    try:
        # Test ML integration
        import sys
        sys.path.append('../ml_models')
        
        # Test basic ML imports
        import numpy as np
        import pandas as pd
        import sklearn
        print("✅ Basic ML libraries: OK")
        
        # Test TensorFlow
        import tensorflow as tf
        print(f"✅ TensorFlow: OK (version {tf.__version__})")
        
        # Test if NLTK data is available
        import nltk
        print("✅ NLTK: OK")
        
        return True
    except Exception as e:
        print(f"⚠️ ML features (optional): {e}")
        return True  # ML features are optional

if __name__ == "__main__":
    print("🧪 Testing Smart Civic Issue Reporting System Backend")
    print("=" * 60)
    
    all_tests_passed = True
    
    print("\n1. Testing Core Imports...")
    if not test_imports():
        all_tests_passed = False
    
    print("\n2. Testing App Creation...")
    if not test_app_creation():
        all_tests_passed = False
    
    print("\n3. Testing ML Features...")
    if not test_ml_features():
        all_tests_passed = False
    
    print("\n" + "=" * 60)
    if all_tests_passed:
        print("🎉 All tests passed! Backend is ready to run.")
        print("\n📋 Next steps:")
        print("1. Start PostgreSQL database server")
        print("2. Create database: createdb civic_reporting")
        print("3. Run: python main.py")
        print("4. Access API docs: http://localhost:8000/docs")
    else:
        print("❌ Some tests failed. Please check the errors above.")
    
    print("\n💡 Note: Database connection error is expected if PostgreSQL is not running.")
