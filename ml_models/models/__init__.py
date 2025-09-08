"""
ML Models Package for Smart Civic Issue Reporting System
"""

# Version information
__version__ = "1.0.0"

# Import main classes for easy access
try:
    from .image_classifier import CivicIssueImageClassifier, get_image_classifier
    from .text_classifier import CivicIssueTextClassifier, get_text_classifier  
    from .audio_classifier import CivicIssueAudioClassifier, get_audio_classifier
    
    __all__ = [
        "CivicIssueImageClassifier",
        "CivicIssueTextClassifier", 
        "CivicIssueAudioClassifier",
        "get_image_classifier",
        "get_text_classifier",
        "get_audio_classifier"
    ]
    
except ImportError as e:
    import logging
    logging.warning(f"Some ML model imports failed: {e}")
    __all__ = []
