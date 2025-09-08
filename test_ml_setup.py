#!/usr/bin/env python3
"""
Simple test script to verify ML models and backend integration
Tests basic functionality without requiring full dependency installation
"""
import sys
import os
import logging
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent
sys.path.append(str(project_root))
sys.path.append(str(project_root / 'ml_models'))
sys.path.append(str(project_root / 'ml_models' / 'models'))
sys.path.append(str(project_root / 'ml_models' / 'utils'))
sys.path.append(str(project_root / 'backend'))

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def test_imports():
    """Test that all modules can be imported"""
    logger.info("🧪 Testing imports...")
    
    results = {}
    
    # Test ML model imports
    try:
        from ml_models.models.image_classifier import CivicIssueImageClassifier, get_image_classifier
        results['image_classifier'] = "✅ OK"
    except ImportError as e:
        results['image_classifier'] = f"❌ FAILED: {e}"
    
    try:
        from ml_models.models.text_classifier import CivicIssueTextClassifier, get_text_classifier
        results['text_classifier'] = "✅ OK"
    except ImportError as e:
        results['text_classifier'] = f"❌ FAILED: {e}"
    
    try:
        from ml_models.models.audio_classifier import CivicIssueAudioClassifier, get_audio_classifier
        results['audio_classifier'] = "✅ OK"  # Should work even without librosa
    except ImportError as e:
        results['audio_classifier'] = f"❌ FAILED: {e}"
    
    # Test ML integration
    try:
        from ml_models.utils.ml_integration import MLModelManager, get_ml_manager
        results['ml_integration'] = "✅ OK"
    except ImportError as e:
        results['ml_integration'] = f"❌ FAILED: {e}"
    
    # Test training script
    try:
        from ml_models.training.train_models import train_image_classifier
        results['training_script'] = "✅ OK"
    except ImportError as e:
        results['training_script'] = f"❌ FAILED: {e}"
    
    # Test backend file handler
    try:
        from backend.app.file_handler import LocalFileHandler, get_file_handler
        results['file_handler'] = "✅ OK"
    except ImportError as e:
        results['file_handler'] = f"❌ FAILED: {e}"
    
    # Test ML endpoints
    try:
        from backend.app.ml_endpoints import ml_router
        results['ml_endpoints'] = "✅ OK"
    except ImportError as e:
        results['ml_endpoints'] = f"❌ FAILED: {e}"
    
    return results

def test_basic_functionality():
    """Test basic functionality without training"""
    logger.info("🔧 Testing basic functionality...")
    
    results = {}
    
    # Test image classifier creation
    try:
        from ml_models.models.image_classifier import CivicIssueImageClassifier
        classifier = CivicIssueImageClassifier()
        model = classifier.create_model()
        results['image_model_creation'] = f"✅ OK - Model has {model.count_params():,} parameters"
    except Exception as e:
        results['image_model_creation'] = f"❌ FAILED: {e}"
    
    # Test text classifier creation
    try:
        from ml_models.models.text_classifier import CivicIssueTextClassifier
        classifier = CivicIssueTextClassifier()
        test_text = "This is a test pothole report"
        processed = classifier.preprocess_text(test_text)
        results['text_preprocessing'] = f"✅ OK - Processed: '{processed}'"
    except Exception as e:
        results['text_preprocessing'] = f"❌ FAILED: {e}"
    
    # Test audio classifier creation (should handle missing dependencies)
    try:
        from ml_models.models.audio_classifier import CivicIssueAudioClassifier
        classifier = CivicIssueAudioClassifier()
        results['audio_classifier_init'] = "✅ OK - Initialized (dependencies may be missing)"
    except Exception as e:
        results['audio_classifier_init'] = f"❌ FAILED: {e}"
    
    # Test file handler
    try:
        from backend.app.file_handler import LocalFileHandler
        handler = LocalFileHandler("test_uploads")
        stats = handler.get_storage_stats()
        results['file_handler_stats'] = f"✅ OK - Storage stats: {stats}"
    except Exception as e:
        results['file_handler_stats'] = f"❌ FAILED: {e}"
    
    return results

def test_dependency_availability():
    """Check which optional dependencies are available"""
    logger.info("📦 Checking dependency availability...")
    
    dependencies = {
        'tensorflow': 'TensorFlow (required for image classification)',
        'sklearn': 'Scikit-learn (required for text/audio classification)', 
        'nltk': 'NLTK (required for text preprocessing)',
        'librosa': 'Librosa (optional for advanced audio features)',
        'speech_recognition': 'SpeechRecognition (optional for speech-to-text)',
        'pydub': 'PyDub (optional for audio conversion)',
        'fastapi': 'FastAPI (required for backend)',
        'aiofiles': 'aiofiles (required for async file handling)'
    }
    
    results = {}
    
    for dep, description in dependencies.items():
        try:
            __import__(dep)
            results[dep] = f"✅ Available - {description}"
        except ImportError:
            results[dep] = f"❌ Missing - {description}"
    
    return results

def main():
    """Run all tests"""
    logger.info("🚀 Starting Smart Civic Issue Reporting System - ML Module Tests")
    logger.info("=" * 70)
    
    # Test imports
    import_results = test_imports()
    logger.info("\n📁 Import Tests:")
    for test, result in import_results.items():
        logger.info(f"  {test:20}: {result}")
    
    # Test functionality  
    func_results = test_basic_functionality()
    logger.info("\n🔧 Functionality Tests:")
    for test, result in func_results.items():
        logger.info(f"  {test:20}: {result}")
    
    # Check dependencies
    dep_results = test_dependency_availability()
    logger.info("\n📦 Dependency Check:")
    for dep, result in dep_results.items():
        logger.info(f"  {dep:20}: {result}")
    
    # Summary
    logger.info("\n" + "=" * 70)
    total_tests = len(import_results) + len(func_results)
    passed_tests = sum(1 for r in list(import_results.values()) + list(func_results.values()) if "✅" in r)
    
    logger.info(f"📊 Summary: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        logger.info("🎉 All tests passed! The ML system is ready to use.")
    else:
        logger.info("⚠️  Some tests failed. Check the results above and install missing dependencies.")
        logger.info("\n💡 To install missing dependencies:")
        logger.info("   pip install -r backend/requirements.txt")
        logger.info("   python -c \"import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')\"")
    
    logger.info("=" * 70)

if __name__ == "__main__":
    main()
