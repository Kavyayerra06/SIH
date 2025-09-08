#!/usr/bin/env python3
"""
Setup script for Smart Civic Issue Reporting System - ML Module
Handles dependency installation, NLTK data download, and system verification
"""
import subprocess
import sys
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def run_command(cmd, description):
    """Run a command and handle errors"""
    logger.info(f"🔧 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if result.returncode != 0:
            logger.error(f"❌ Failed: {result.stderr}")
            return False
        logger.info(f"✅ {description} completed successfully")
        return True
    except Exception as e:
        logger.error(f"❌ Error during {description}: {e}")
        return False

def setup_nltk_data():
    """Download required NLTK data"""
    logger.info("📚 Setting up NLTK data...")
    
    nltk_commands = [
        "import nltk; nltk.download('punkt')",
        "import nltk; nltk.download('punkt_tab')", 
        "import nltk; nltk.download('stopwords')",
        "import nltk; nltk.download('wordnet')",
        "import nltk; nltk.download('averaged_perceptron_tagger')"
    ]
    
    for cmd in nltk_commands:
        try:
            subprocess.run([sys.executable, "-c", cmd], check=True)
        except subprocess.CalledProcessError as e:
            logger.warning(f"⚠️ NLTK download warning: {e}")
    
    logger.info("✅ NLTK data setup completed")

def verify_installation():
    """Verify that everything is working"""
    logger.info("🧪 Verifying installation...")
    
    test_script = Path(__file__).parent / "test_ml_setup.py"
    
    if test_script.exists():
        success = run_command(
            f"{sys.executable} {test_script}",
            "Running verification tests"
        )
        return success
    else:
        logger.warning("⚠️ Test script not found, skipping verification")
        return True

def main():
    """Main setup process"""
    logger.info("🚀 Smart Civic Issue Reporting System - ML Setup")
    logger.info("=" * 60)
    
    project_root = Path(__file__).parent
    requirements_file = project_root / "ml_models" / "requirements.txt"
    backend_requirements = project_root / "backend" / "requirements.txt"
    
    # Step 1: Install Python dependencies
    if requirements_file.exists():
        success = run_command(
            f"{sys.executable} -m pip install -r {requirements_file}",
            "Installing ML dependencies"
        )
        if not success:
            logger.error("❌ Failed to install ML dependencies")
            return False
    
    # Step 2: Install backend dependencies (includes additional packages)
    if backend_requirements.exists():
        success = run_command(
            f"{sys.executable} -m pip install -r {backend_requirements}",
            "Installing backend dependencies"
        )
        if not success:
            logger.warning("⚠️ Some backend dependencies may not have installed")
    
    # Step 3: Setup NLTK data
    setup_nltk_data()
    
    # Step 4: Create necessary directories
    logger.info("📁 Creating directory structure...")
    directories = [
        "ml_models/models/saved",
        "ml_models/data/synthetic_images",
        "uploads/images",
        "uploads/audio", 
        "uploads/videos",
        "uploads/documents",
        "logs"
    ]
    
    for directory in directories:
        dir_path = project_root / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"✅ Created: {directory}")
    
    # Step 5: Verify installation
    verify_installation()
    
    logger.info("=" * 60)
    logger.info("🎉 Setup completed!")
    logger.info("")
    logger.info("📋 Next steps:")
    logger.info("1. Generate training data: cd ml_models/data && python generate_dataset.py --dataset all")
    logger.info("2. Train models: cd ml_models/training && python train_models.py --model all")
    logger.info("3. Start backend: cd backend && uvicorn main:app --reload")
    logger.info("4. Test ML endpoints: curl http://localhost:8000/api/v1/ml/status")
    logger.info("=" * 60)

if __name__ == "__main__":
    main()
