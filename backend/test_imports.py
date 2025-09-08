#!/usr/bin/env python3
"""
Backend import test script
"""

print("Testing backend imports...")

try:
    from app.models import *
    print("✓ Models imported successfully")
except Exception as e:
    print(f"✗ Models import failed: {e}")

try:
    from app.auth import *
    print("✓ Auth imported successfully")
except Exception as e:
    print(f"✗ Auth import failed: {e}")

try:
    from app.database import *
    print("✓ Database imported successfully")
except Exception as e:
    print(f"✗ Database import failed: {e}")

try:
    from app.schemas import *
    print("✓ Schemas imported successfully")
except Exception as e:
    print(f"✗ Schemas import failed: {e}")

try:
    from app.routes.admin import *
    print("✓ Admin routes imported successfully")
except Exception as e:
    print(f"✗ Admin routes import failed: {e}")

try:
    from app.routes.auth import *
    print("✓ Auth routes imported successfully")
except Exception as e:
    print(f"✗ Auth routes import failed: {e}")

try:
    from app.routes.issue_types import *
    print("✓ Issue types routes imported successfully")
except Exception as e:
    print(f"✗ Issue types routes import failed: {e}")

try:
    from app.routes.notifications import *
    print("✓ Notifications routes imported successfully")
except Exception as e:
    print(f"✗ Notifications routes import failed: {e}")

try:
    from app.routes.reports import *
    print("✓ Reports routes imported successfully")
except Exception as e:
    print(f"✗ Reports routes import failed: {e}")

try:
    from app.ml_endpoints import *
    print("✓ ML endpoints imported successfully")
except Exception as e:
    print(f"✗ ML endpoints import failed: {e}")

try:
    from app.file_handler import *
    print("✓ File handler imported successfully")
except Exception as e:
    print(f"✗ File handler import failed: {e}")

print("\nTesting ML imports...")

try:
    import tensorflow as tf
    print(f"✓ TensorFlow: {tf.__version__}")
except Exception as e:
    print(f"✗ TensorFlow: {e}")

try:
    import librosa
    print(f"✓ Librosa: {librosa.__version__}")
except Exception as e:
    print(f"✗ Librosa: {e}")

try:
    import sklearn
    print(f"✓ Scikit-learn: {sklearn.__version__}")
except Exception as e:
    print(f"✗ Scikit-learn: {e}")

try:
    import cv2
    print(f"✓ OpenCV: {cv2.__version__}")
except Exception as e:
    print(f"✗ OpenCV: {e}")

try:
    import nltk
    print(f"✓ NLTK: {nltk.__version__}")
except Exception as e:
    print(f"✗ NLTK: {e}")

print("\n" + "="*50)
print("Import test completed!")
