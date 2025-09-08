"""
ML integration utilities for backend API
"""

__version__ = "1.0.0"

# Import main integration functions for easy access
try:
    from .ml_integration import (
        get_ml_manager,
        classify_issue_image,
        classify_issue_text, 
        classify_issue_audio,
        analyze_complete_issue
    )
    
    __all__ = [
        "get_ml_manager",
        "classify_issue_image",
        "classify_issue_text",
        "classify_issue_audio", 
        "analyze_complete_issue"
    ]
    
except ImportError as e:
    import logging
    logging.warning(f"ML integration imports failed: {e}")
    __all__ = []
