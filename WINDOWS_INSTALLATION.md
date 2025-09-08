# Windows Installation Guide - Smart Civic Issue Reporting System

## 🔧 Fixed Installation for Windows + Python 3.13

The original requirements.txt had compatibility issues with Windows and Python 3.13. This guide provides working solutions.

## ✅ Quick Fix

**Use the fixed requirements file:**

```powershell
pip install -r requirements-fixed.txt
```

This file contains tested, working versions for Windows.

## 🐛 Common Windows Issues & Solutions

### Issue 1: psycopg2-binary installation fails

**Error:**
```
Error: pg_config executable not found.
```

**Solution:**
```powershell
# Use specific working version
pip install psycopg2-binary==2.9.7

# Or use alternative driver
pip install asyncpg
```

### Issue 2: TensorFlow GPU conflicts

**Error:**
```
Could not find a version that satisfies the requirement tensorflow==2.15.0
```

**Solution:**
```powershell
# Use CPU version (more compatible)
pip install tensorflow-cpu>=2.15.0
```

### Issue 3: Audio processing libraries fail

**Error:**
```
Failed building wheel for librosa
```

**Solution:**
```powershell
# Skip audio features for now
# They're optional and can be added later
```

### Issue 4: Spatial database libraries fail

**Error:**
```
Failed to install geoalchemy2
```

**Solution:**
```powershell
# Install PostGIS first, or skip spatial features
# The system works without them
```

## 📋 Step-by-Step Windows Installation

### 1. Prerequisites

```powershell
# Check Python version
python --version
# Should be 3.11+ (3.13 works)

# Upgrade pip
python -m pip install --upgrade pip
```

### 2. Core Installation (Always Works)

```powershell
# Install core backend dependencies
pip install fastapi==0.104.1
pip install uvicorn[standard]==0.24.0
pip install python-multipart==0.0.6
pip install sqlalchemy==2.0.23
pip install psycopg2-binary==2.9.7
pip install aiofiles==23.2.0
pip install pydantic[email]==2.5.0
pip install httpx==0.25.2
pip install pillow
```

### 3. ML Dependencies (Basic)

```powershell
# Install ML libraries
pip install numpy pandas scikit-learn
pip install tensorflow-cpu
pip install matplotlib seaborn joblib
```

### 4. Development Tools

```powershell
# Install development tools
pip install pytest black flake8
```

### 5. Optional Features (Add as needed)

```powershell
# Computer Vision
pip install opencv-python

# Natural Language Processing
pip install nltk

# Configuration Management
pip install python-decouple

# Authentication (if needed)
pip install python-jose[cryptography] passlib[bcrypt]
```

## 🚀 Test Your Installation

Create a test file `test_installation.py`:

```python
# Test core backend
try:
    import fastapi
    import uvicorn
    import sqlalchemy
    import psycopg2
    print("✅ Backend dependencies OK")
except ImportError as e:
    print(f"❌ Backend issue: {e}")

# Test ML dependencies
try:
    import tensorflow as tf
    import sklearn
    import pandas as pd
    import numpy as np
    print("✅ ML dependencies OK")
except ImportError as e:
    print(f"⚠️ ML issue (optional): {e}")

# Test optional features
try:
    import cv2
    print("✅ OpenCV OK")
except ImportError:
    print("⚠️ OpenCV not installed (optional)")

try:
    import nltk
    print("✅ NLTK OK")
except ImportError:
    print("⚠️ NLTK not installed (optional)")

print("🎉 Installation test complete!")
```

Run the test:
```powershell
python test_installation.py
```

## 🔄 Alternative Installation Methods

### Method 1: Conda (Recommended for ML)

```powershell
# Install Miniconda first
# Then create environment
conda create -n civic-reporting python=3.11
conda activate civic-reporting

# Install packages via conda (better Windows compatibility)
conda install fastapi uvicorn sqlalchemy
conda install tensorflow scikit-learn pandas numpy
conda install opencv matplotlib seaborn

# Install remaining via pip
pip install psycopg2-binary==2.9.7 aiofiles pydantic[email]
```

### Method 2: Docker (Avoid Windows issues)

```powershell
# Build and run in container
docker build -t civic-reporting .
docker run -p 8000:8000 civic-reporting
```

## 📝 Minimal Working Configuration

If you just want the backend to work:

```powershell
# Absolute minimum for backend API
pip install fastapi uvicorn sqlalchemy psycopg2-binary==2.9.7 aiofiles pydantic[email]

# Test the backend
cd backend
python main.py
```

## 🎯 What Works vs What's Optional

### ✅ Always Works on Windows:
- FastAPI backend
- Database connectivity (PostgreSQL)
- File uploads
- Basic ML (scikit-learn)
- TensorFlow CPU

### ⚠️ Optional (may have issues):
- TensorFlow GPU
- Audio processing (librosa, pydub)
- Spatial databases (PostGIS)
- Advanced NLP (transformers)
- JWT authentication libraries

### ❌ Known Issues:
- PyTorch with CUDA on some Windows setups
- librosa on Python 3.13
- Some spatial geometry libraries

## 🆘 Troubleshooting

### If installation still fails:

1. **Use the fixed requirements:**
   ```powershell
   pip install -r requirements-fixed.txt
   ```

2. **Install core packages only:**
   ```powershell
   pip install -r requirements-minimal.txt
   ```

3. **Try conda instead of pip:**
   ```powershell
   conda install --file requirements-conda.txt
   ```

4. **Use virtual environment:**
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements-fixed.txt
   ```

5. **Check Python/pip versions:**
   ```powershell
   python --version
   pip --version
   # Update if needed:
   python -m pip install --upgrade pip
   ```

## ✅ Success Indicators

Your installation is successful when:
- ✅ `pip install -r requirements-fixed.txt` completes
- ✅ `python test_installation.py` shows core dependencies OK
- ✅ You can run `python backend/main.py` without errors
- ✅ You can access `http://localhost:8000/docs`

## 🎉 Next Steps

After successful installation:
1. Set up your PostgreSQL database
2. Configure environment variables (.env file)
3. Run database migrations: `alembic upgrade head`
4. Start the server: `uvicorn main:app --reload`
5. Access the API docs: `http://localhost:8000/docs`

---

**Need help?** The system is designed to work with minimal dependencies. Start with the core backend and add features gradually!
