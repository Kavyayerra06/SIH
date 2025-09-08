"""
ML Model Integration Utilities for Backend API
Provides interface between ML models and FastAPI backend
"""
import os
import sys
import asyncio
import logging
from typing import Dict, List, Optional, Union
import tempfile
import aiofiles
from fastapi import UploadFile, HTTPException
import io

# Add models to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'models'))

try:
    from models.image_classifier import get_image_classifier, classify_civic_issue_image_bytes
    from models.text_classifier import get_text_classifier, classify_civic_issue_text
    from models.audio_classifier import get_audio_classifier, classify_civic_issue_audio
except ImportError as e:
    logging.warning(f"Could not import ML models: {e}")
    logging.warning("ML functionality will be limited")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MLModelManager:
    """Manages all ML models and provides unified interface"""
    
    def __init__(self):
        """Initialize ML model manager"""
        self.image_classifier = None
        self.text_classifier = None
        self.audio_classifier = None
        self.models_loaded = False
        
    async def initialize_models(self):
        """Initialize all ML models asynchronously"""
        if self.models_loaded:
            return
        
        try:
            logger.info("Initializing ML models...")
            
            # Initialize models in executor to avoid blocking
            loop = asyncio.get_event_loop()
            
            # Load image classifier
            try:
                self.image_classifier = await loop.run_in_executor(
                    None, get_image_classifier
                )
                logger.info("Image classifier loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load image classifier: {e}")
                self.image_classifier = None
            
            # Load text classifier
            try:
                self.text_classifier = await loop.run_in_executor(
                    None, get_text_classifier
                )
                logger.info("Text classifier loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load text classifier: {e}")
                self.text_classifier = None
            
            # Load audio classifier
            try:
                self.audio_classifier = await loop.run_in_executor(
                    None, get_audio_classifier
                )
                logger.info("Audio classifier loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load audio classifier: {e}")
                self.audio_classifier = None
            
            self.models_loaded = True
            logger.info("ML models initialization completed")
            
        except Exception as e:
            logger.error(f"Error initializing ML models: {e}")
            raise

    async def classify_image(self, image_file: UploadFile) -> Dict[str, any]:
        """
        Classify an uploaded image
        
        Args:
            image_file: Uploaded image file
            
        Returns:
            Classification results
        """
        if not self.image_classifier:
            raise HTTPException(
                status_code=503,
                detail="Image classification service not available"
            )
        
        try:
            # Read image data
            image_data = await image_file.read()
            
            # Reset file pointer
            await image_file.seek(0)
            
            # Classify image
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, 
                classify_civic_issue_image_bytes,
                image_data
            )
            
            return {
                "success": True,
                "classification": result,
                "file_info": {
                    "filename": image_file.filename,
                    "content_type": image_file.content_type,
                    "size": len(image_data)
                }
            }
            
        except Exception as e:
            logger.error(f"Error classifying image: {e}")
            return {
                "success": False,
                "error": str(e),
                "classification": None
            }

    async def classify_text(self, text: str) -> Dict[str, any]:
        """
        Classify text description
        
        Args:
            text: Text description to classify
            
        Returns:
            Classification results
        """
        if not self.text_classifier:
            raise HTTPException(
                status_code=503,
                detail="Text classification service not available"
            )
        
        try:
            # Classify text
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                classify_civic_issue_text,
                text
            )
            
            return {
                "success": True,
                "classification": result,
                "input_text": text
            }
            
        except Exception as e:
            logger.error(f"Error classifying text: {e}")
            return {
                "success": False,
                "error": str(e),
                "classification": None
            }

    async def classify_audio(self, audio_file: UploadFile) -> Dict[str, any]:
        """
        Classify audio file and perform speech-to-text
        
        Args:
            audio_file: Uploaded audio file
            
        Returns:
            Classification and speech-to-text results
        """
        if not self.audio_classifier:
            raise HTTPException(
                status_code=503,
                detail="Audio classification service not available"
            )
        
        temp_file_path = None
        try:
            # Save audio to temporary file
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            temp_file_path = temp_file.name
            
            # Write audio data to temp file
            audio_data = await audio_file.read()
            await audio_file.seek(0)
            
            with open(temp_file_path, 'wb') as f:
                f.write(audio_data)
            
            # Classify audio
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                classify_civic_issue_audio,
                temp_file_path
            )
            
            return {
                "success": True,
                "classification": result,
                "file_info": {
                    "filename": audio_file.filename,
                    "content_type": audio_file.content_type,
                    "size": len(audio_data)
                }
            }
            
        except Exception as e:
            logger.error(f"Error classifying audio: {e}")
            return {
                "success": False,
                "error": str(e),
                "classification": None
            }
        finally:
            # Clean up temporary file
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.unlink(temp_file_path)
                except Exception as e:
                    logger.warning(f"Could not delete temp file {temp_file_path}: {e}")

    async def analyze_civic_issue(self, 
                                image_file: Optional[UploadFile] = None,
                                text: Optional[str] = None,
                                audio_file: Optional[UploadFile] = None) -> Dict[str, any]:
        """
        Comprehensive analysis of a civic issue using all available modalities
        
        Args:
            image_file: Optional image file
            text: Optional text description
            audio_file: Optional audio file
            
        Returns:
            Combined analysis results
        """
        if not any([image_file, text, audio_file]):
            raise HTTPException(
                status_code=400,
                detail="At least one input (image, text, or audio) must be provided"
            )
        
        results = {
            "analysis_id": f"analysis_{hash(str(asyncio.get_event_loop().time()))}",
            "timestamp": asyncio.get_event_loop().time(),
            "inputs": {
                "has_image": image_file is not None,
                "has_text": text is not None,
                "has_audio": audio_file is not None
            },
            "results": {}
        }
        
        # Analyze image if provided
        if image_file:
            try:
                image_result = await self.classify_image(image_file)
                results["results"]["image"] = image_result
            except Exception as e:
                logger.error(f"Error in image analysis: {e}")
                results["results"]["image"] = {"success": False, "error": str(e)}
        
        # Analyze text if provided
        if text:
            try:
                text_result = await self.classify_text(text)
                results["results"]["text"] = text_result
            except Exception as e:
                logger.error(f"Error in text analysis: {e}")
                results["results"]["text"] = {"success": False, "error": str(e)}
        
        # Analyze audio if provided
        if audio_file:
            try:
                audio_result = await self.classify_audio(audio_file)
                results["results"]["audio"] = audio_result
            except Exception as e:
                logger.error(f"Error in audio analysis: {e}")
                results["results"]["audio"] = {"success": False, "error": str(e)}
        
        # Combine results for final prediction
        combined_prediction = self._combine_predictions(results["results"])
        results["combined_prediction"] = combined_prediction
        
        return results

    def _combine_predictions(self, analysis_results: Dict[str, any]) -> Dict[str, any]:
        """
        Combine predictions from different modalities
        
        Args:
            analysis_results: Results from different modalities
            
        Returns:
            Combined prediction
        """
        combined = {
            "issue_type": "unknown",
            "confidence": 0.0,
            "severity": "medium",
            "urgency": "moderate",
            "category": "other",
            "reasoning": []
        }
        
        successful_analyses = []
        
        # Extract successful predictions
        if "image" in analysis_results and analysis_results["image"].get("success"):
            img_pred = analysis_results["image"]["classification"]
            successful_analyses.append({
                "modality": "image",
                "prediction": img_pred.get("predicted_class", "unknown"),
                "confidence": img_pred.get("confidence", 0.0)
            })
            combined["reasoning"].append(f"Image shows: {img_pred.get('predicted_class', 'unknown')}")
        
        if "text" in analysis_results and analysis_results["text"].get("success"):
            text_pred = analysis_results["text"]["classification"]
            successful_analyses.append({
                "modality": "text",
                "category": text_pred["category"]["predicted"],
                "severity": text_pred["severity"]["predicted"],
                "urgency": text_pred["urgency"]["predicted"],
                "confidence": text_pred["category"]["confidence"]
            })
            combined["reasoning"].append(f"Text indicates: {text_pred['category']['predicted']} issue")
            combined["severity"] = text_pred["severity"]["predicted"]
            combined["urgency"] = text_pred["urgency"]["predicted"]
            combined["category"] = text_pred["category"]["predicted"]
        
        if "audio" in analysis_results and analysis_results["audio"].get("success"):
            audio_pred = analysis_results["audio"]["classification"]
            speech_text = audio_pred.get("speech_to_text", {}).get("transcription")
            if speech_text and speech_text != "Could not transcribe audio":
                combined["reasoning"].append(f"Audio transcript: {speech_text}")
        
        # Determine primary issue type
        if successful_analyses:
            # Use the prediction with highest confidence
            best_prediction = max(successful_analyses, key=lambda x: x.get("confidence", 0.0))
            
            if "prediction" in best_prediction:
                combined["issue_type"] = best_prediction["prediction"]
                combined["confidence"] = best_prediction["confidence"]
            elif "category" in best_prediction:
                combined["issue_type"] = best_prediction["category"]
                combined["confidence"] = best_prediction["confidence"]
        
        # Add summary
        if len(successful_analyses) > 1:
            combined["reasoning"].append(f"Analysis based on {len(successful_analyses)} modalities")
        elif len(successful_analyses) == 1:
            combined["reasoning"].append("Analysis based on single modality")
        else:
            combined["reasoning"].append("No successful analysis")
            combined["confidence"] = 0.0
        
        return combined

    def get_model_status(self) -> Dict[str, any]:
        """Get status of all ML models"""
        return {
            "models_loaded": self.models_loaded,
            "image_classifier": self.image_classifier is not None,
            "text_classifier": self.text_classifier is not None,
            "audio_classifier": self.audio_classifier is not None,
            "status": "ready" if self.models_loaded else "not_initialized"
        }


# Global ML model manager instance
ml_manager = MLModelManager()

async def get_ml_manager() -> MLModelManager:
    """Get or create the global ML manager instance"""
    if not ml_manager.models_loaded:
        await ml_manager.initialize_models()
    return ml_manager

# Convenience functions for direct use
async def classify_issue_image(image_file: UploadFile) -> Dict[str, any]:
    """Classify an image file"""
    manager = await get_ml_manager()
    return await manager.classify_image(image_file)

async def classify_issue_text(text: str) -> Dict[str, any]:
    """Classify text description"""
    manager = await get_ml_manager()
    return await manager.classify_text(text)

async def classify_issue_audio(audio_file: UploadFile) -> Dict[str, any]:
    """Classify audio file"""
    manager = await get_ml_manager()
    return await manager.classify_audio(audio_file)

async def analyze_complete_issue(image_file: Optional[UploadFile] = None,
                               text: Optional[str] = None,
                               audio_file: Optional[UploadFile] = None) -> Dict[str, any]:
    """Perform complete multi-modal analysis"""
    manager = await get_ml_manager()
    return await manager.analyze_civic_issue(image_file, text, audio_file)
