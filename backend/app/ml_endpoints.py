"""
ML-enabled API endpoints for Smart Civic Issue Reporting System
Integrates ML models with the existing FastAPI backend
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import JSONResponse
from typing import Optional, List
import logging
import sys
import os

# Add ML utils to path
ml_models_path = os.path.join(os.path.dirname(__file__), '..', '..', 'ml_models')
utils_path = os.path.join(ml_models_path, 'utils')
sys.path.insert(0, ml_models_path)
sys.path.insert(0, utils_path)

# Import the stub implementations directly since ml_integration doesn't exist yet
ML_AVAILABLE = False
logging.warning("ML integration not available - using stub implementations")

# Use stub implementations from the bottom of this file
async def get_ml_manager():
    """Get ML manager instance"""
    from ml_endpoints import MLManager
    return MLManager()

async def classify_issue_image(image):
    """Stub function for image classification"""
    return {
        "success": False,
        "message": "ML functionality not implemented yet",
        "classification": {
            "predicted_class": "other",
            "confidence": 0.0,
            "probabilities": {}
        }
    }

async def classify_issue_text(text):
    """Stub function for text classification"""
    return {
        "success": False,
        "message": "ML functionality not implemented yet",
        "classification": {
            "category": {
                "predicted": "other",
                "confidence": 0.0,
                "probabilities": {}
            },
            "severity": {
                "predicted": "low",
                "confidence": 0.0,
                "probabilities": {}
            },
            "urgency": {
                "predicted": "not_urgent",
                "confidence": 0.0,
                "probabilities": {}
            }
        }
    }

async def classify_issue_audio(audio):
    """Stub function for audio classification"""
    return {
        "success": False,
        "message": "ML functionality not implemented yet",
        "transcription": "",
        "classification": {
            "predicted_class": "speech",
            "confidence": 0.0,
            "probabilities": {}
        }
    }

async def analyze_complete_issue(image_file=None, text=None, audio_file=None):
    """Stub function for complete issue analysis"""
    return {
        "success": False,
        "message": "ML functionality not implemented yet",
        "analysis": {
            "combined_category": "other",
            "combined_severity": "low",
            "combined_urgency": "not_urgent",
            "confidence_score": 0.0
        },
        "individual_results": {
            "image": None,
            "text": None,
            "audio": None
        }
    }

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create router for ML endpoints
ml_router = APIRouter(prefix="/api/v1/ml", tags=["Machine Learning"])

@ml_router.get("/status")
async def get_ml_status():
    """Get the status of ML models"""
    if not ML_AVAILABLE:
        return {
            "available": False,
            "message": "ML functionality not available",
            "models": {
                "image_classifier": False,
                "text_classifier": False,
                "audio_classifier": False
            }
        }
    
    try:
        manager = await get_ml_manager()
        status = manager.get_model_status()
        return {
            "available": True,
            "message": "ML functionality available",
            "models": status
        }
    except Exception as e:
        logger.error(f"Error getting ML status: {e}")
        return {
            "available": False,
            "message": f"Error: {str(e)}",
            "models": {}
        }

@ml_router.post("/classify/image")
async def classify_image_endpoint(
    image: UploadFile = File(..., description="Image file to classify")
):
    """
    Classify an uploaded image to identify civic issue type
    
    - **image**: Image file (JPEG, PNG, etc.)
    
    Returns classification results with predicted issue type and confidence
    """
    if not ML_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="ML functionality not available"
        )
    
    # Validate file type
    if not image.content_type.startswith('image/'):
        raise HTTPException(
            status_code=400,
            detail="File must be an image"
        )
    
    try:
        result = await classify_issue_image(image)
        return JSONResponse(
            status_code=200,
            content=result
        )
    except Exception as e:
        logger.error(f"Error in image classification: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Classification failed: {str(e)}"
        )

@ml_router.post("/classify/text")
async def classify_text_endpoint(
    text: str = Form(..., description="Text description to classify")
):
    """
    Classify text description to extract metadata like severity, urgency, and category
    
    - **text**: Text description of the civic issue
    
    Returns classification results with category, severity, and urgency predictions
    """
    if not ML_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="ML functionality not available"
        )
    
    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Text description cannot be empty"
        )
    
    try:
        result = await classify_issue_text(text.strip())
        return JSONResponse(
            status_code=200,
            content=result
        )
    except Exception as e:
        logger.error(f"Error in text classification: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Classification failed: {str(e)}"
        )

@ml_router.post("/classify/audio")
async def classify_audio_endpoint(
    audio: UploadFile = File(..., description="Audio file to classify and transcribe")
):
    """
    Classify audio file and perform speech-to-text conversion
    
    - **audio**: Audio file (WAV, MP3, etc.)
    
    Returns classification results and speech transcription
    """
    if not ML_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="ML functionality not available"
        )
    
    # Validate file type
    if not audio.content_type.startswith('audio/'):
        raise HTTPException(
            status_code=400,
            detail="File must be an audio file"
        )
    
    try:
        result = await classify_issue_audio(audio)
        return JSONResponse(
            status_code=200,
            content=result
        )
    except Exception as e:
        logger.error(f"Error in audio classification: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Classification failed: {str(e)}"
        )

@ml_router.post("/analyze/complete")
async def analyze_complete_issue_endpoint(
    image: Optional[UploadFile] = File(None, description="Optional image file"),
    audio: Optional[UploadFile] = File(None, description="Optional audio file"),
    text: Optional[str] = Form(None, description="Optional text description")
):
    """
    Perform comprehensive multi-modal analysis of a civic issue
    
    - **image**: Optional image file
    - **audio**: Optional audio file  
    - **text**: Optional text description
    
    At least one input must be provided. Returns combined analysis from all modalities.
    """
    if not ML_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="ML functionality not available"
        )
    
    # Validate that at least one input is provided
    if not any([image, audio, text]):
        raise HTTPException(
            status_code=400,
            detail="At least one input (image, audio, or text) must be provided"
        )
    
    # Validate file types
    if image and not image.content_type.startswith('image/'):
        raise HTTPException(
            status_code=400,
            detail="Image file must be an image"
        )
    
    if audio and not audio.content_type.startswith('audio/'):
        raise HTTPException(
            status_code=400,
            detail="Audio file must be an audio file"
        )
    
    # Clean text input
    clean_text = text.strip() if text else None
    if clean_text == "":
        clean_text = None
    
    try:
        result = await analyze_complete_issue(
            image_file=image,
            text=clean_text,
            audio_file=audio
        )
        return JSONResponse(
            status_code=200,
            content=result
        )
    except Exception as e:
        logger.error(f"Error in complete analysis: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )

@ml_router.post("/predict/severity")
async def predict_severity_endpoint(
    description: str = Form(..., description="Issue description"),
    image: Optional[UploadFile] = File(None, description="Optional image for context")
):
    """
    Predict severity level of a civic issue based on description and optional image
    
    - **description**: Text description of the issue
    - **image**: Optional image for additional context
    
    Returns severity prediction (low, medium, high, critical)
    """
    if not ML_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="ML functionality not available"
        )
    
    if not description.strip():
        raise HTTPException(
            status_code=400,
            detail="Description cannot be empty"
        )
    
    try:
        # Analyze text for severity
        text_result = await classify_issue_text(description.strip())
        
        result = {
            "severity": text_result["classification"]["severity"]["predicted"],
            "confidence": text_result["classification"]["severity"]["confidence"],
            "all_probabilities": text_result["classification"]["severity"]["probabilities"],
            "text_analysis": text_result
        }
        
        # Add image analysis if provided
        if image:
            if not image.content_type.startswith('image/'):
                raise HTTPException(
                    status_code=400,
                    detail="File must be an image"
                )
            
            image_result = await classify_issue_image(image)
            result["image_analysis"] = image_result
            
            # Combine predictions (simple approach - could be more sophisticated)
            if image_result["success"]:
                img_confidence = image_result["classification"]["confidence"]
                text_confidence = result["confidence"]
                
                # Weight text analysis more heavily for severity prediction
                combined_confidence = (text_confidence * 0.7) + (img_confidence * 0.3)
                result["combined_confidence"] = combined_confidence
        
        return JSONResponse(
            status_code=200,
            content=result
        )
        
    except Exception as e:
        logger.error(f"Error in severity prediction: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )

@ml_router.post("/predict/category")
async def predict_category_endpoint(
    description: str = Form(..., description="Issue description"),
    image: Optional[UploadFile] = File(None, description="Optional image for context")
):
    """
    Predict category of a civic issue (infrastructure, sanitation, safety, environment)
    
    - **description**: Text description of the issue
    - **image**: Optional image for additional context
    
    Returns category prediction with confidence scores
    """
    if not ML_AVAILABLE:
        raise HTTPException(
            status_code=503,
            detail="ML functionality not available"
        )
    
    if not description.strip():
        raise HTTPException(
            status_code=400,
            detail="Description cannot be empty"
        )
    
    try:
        # Analyze text for category
        text_result = await classify_issue_text(description.strip())
        
        result = {
            "category": text_result["classification"]["category"]["predicted"],
            "confidence": text_result["classification"]["category"]["confidence"],
            "all_probabilities": text_result["classification"]["category"]["probabilities"],
            "text_analysis": text_result
        }
        
        # Add image analysis if provided
        if image:
            if not image.content_type.startswith('image/'):
                raise HTTPException(
                    status_code=400,
                    detail="File must be an image"
                )
            
            image_result = await classify_issue_image(image)
            result["image_analysis"] = image_result
            
            # Map image predictions to categories
            if image_result["success"]:
                img_class = image_result["classification"]["predicted_class"]
                category_mapping = {
                    "pothole": "infrastructure",
                    "streetlight": "infrastructure", 
                    "trash_bin": "sanitation",
                    "other": text_result["classification"]["category"]["predicted"]
                }
                
                mapped_category = category_mapping.get(img_class, "other")
                result["image_suggested_category"] = mapped_category
        
        return JSONResponse(
            status_code=200,
            content=result
        )
        
    except Exception as e:
        logger.error(f"Error in category prediction: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )

@ml_router.get("/models/info")
async def get_models_info():
    """Get information about available ML models and their capabilities"""
    if not ML_AVAILABLE:
        return {
            "available": False,
            "message": "ML functionality not available"
        }
    
    return {
        "available": True,
        "models": {
            "image_classifier": {
                "name": "Civic Issue Image Classifier",
                "description": "Classifies images into civic issue types",
                "classes": ["pothole", "streetlight", "trash_bin", "other"],
                "input_format": "Images (JPEG, PNG, etc.)",
                "model_type": "CNN with MobileNetV2 backbone"
            },
            "text_classifier": {
                "name": "Civic Issue Text Classifier", 
                "description": "Extracts metadata from text descriptions",
                "categories": ["infrastructure", "sanitation", "safety", "environment", "other"],
                "severity_levels": ["low", "medium", "high", "critical"],
                "urgency_levels": ["not_urgent", "moderate", "urgent", "emergency"],
                "input_format": "Text descriptions",
                "model_type": "TF-IDF + Logistic Regression"
            },
            "audio_classifier": {
                "name": "Civic Issue Audio Classifier",
                "description": "Processes audio recordings and performs speech-to-text",
                "classes": ["speech", "noise", "emergency", "construction", "traffic"],
                "input_format": "Audio files (WAV, MP3, etc.)",
                "features": ["Speech-to-text", "Audio quality analysis", "Sound classification"],
                "model_type": "Random Forest + Speech Recognition"
            }
        },
        "endpoints": {
            "/classify/image": "Classify individual images",
            "/classify/text": "Classify text descriptions", 
            "/classify/audio": "Classify audio and transcribe speech",
            "/analyze/complete": "Multi-modal analysis combining all inputs",
            "/predict/severity": "Predict issue severity level",
            "/predict/category": "Predict issue category"
        }
    }


# Export router for use by main app
router = ml_router

# Function to include the router in the main app
def include_ml_routes(app):
    """Include ML routes in the FastAPI app"""
    app.include_router(ml_router)

"""
ML Integration module for Smart Civic Issue Reporting System
This is a stub implementation to resolve import errors
"""
import logging
from typing import Optional, Dict, Any
from fastapi import UploadFile

logger = logging.getLogger(__name__)

class MLManager:
    """Stub ML Manager class"""
    
    def get_model_status(self):
        """Return status of ML models"""
        return {
            "image_classifier": False,
            "text_classifier": False,
            "audio_classifier": False
        }

async def get_ml_manager():
    """Get ML manager instance"""
    return MLManager()

async def classify_issue_image(image: UploadFile) -> Dict[str, Any]:
    """Stub function for image classification"""
    return {
        "success": False,
        "message": "ML functionality not implemented yet",
        "classification": {
            "predicted_class": "other",
            "confidence": 0.0,
            "probabilities": {}
        }
    }

async def classify_issue_text(text: str) -> Dict[str, Any]:
    """Stub function for text classification"""
    return {
        "success": False,
        "message": "ML functionality not implemented yet",
        "classification": {
            "category": {
                "predicted": "other",
                "confidence": 0.0,
                "probabilities": {}
            },
            "severity": {
                "predicted": "low",
                "confidence": 0.0,
                "probabilities": {}
            },
            "urgency": {
                "predicted": "not_urgent",
                "confidence": 0.0,
                "probabilities": {}
            }
        }
    }

async def classify_issue_audio(audio: UploadFile) -> Dict[str, Any]:
    """Stub function for audio classification"""
    return {
        "success": False,
        "message": "ML functionality not implemented yet",
        "transcription": "",
        "classification": {
            "predicted_class": "speech",
            "confidence": 0.0,
            "probabilities": {}
        }
    }

async def analyze_complete_issue(
    image_file: Optional[UploadFile] = None,
    text: Optional[str] = None,
    audio_file: Optional[UploadFile] = None
) -> Dict[str, Any]:
    """Stub function for complete issue analysis"""
    return {
        "success": False,
        "message": "ML functionality not implemented yet",
        "analysis": {
            "combined_category": "other",
            "combined_severity": "low",
            "combined_urgency": "not_urgent",
            "confidence_score": 0.0
        },
        "individual_results": {
            "image": None,
            "text": None,
            "audio": None
        }
    }
