"""
Image Classification Model for Civic Issue Detection
Classifies images into categories: pothole, streetlight, trash_bin, other
"""
import os
import io
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import cv2
from PIL import Image
import joblib
from typing import List, Tuple, Dict
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CivicIssueImageClassifier:
    def __init__(self, model_path: str = None):
        """
        Initialize the image classifier
        
        Args:
            model_path: Path to saved model, if None will use default
        """
        self.model = None
        self.class_names = ['pothole', 'streetlight', 'trash_bin', 'other']
        self.img_size = (224, 224)
        self.model_path = model_path or "models/civic_issue_classifier.h5"
        
        # Load model if it exists
        if os.path.exists(self.model_path):
            self.load_model()
        else:
            logger.info("No pre-trained model found. Call train_model() first.")

    def create_model(self) -> keras.Model:
        """
        Create a CNN model for image classification
        Using transfer learning with MobileNetV2
        """
        # Base model (pre-trained on ImageNet)
        base_model = keras.applications.MobileNetV2(
            weights='imagenet',
            include_top=False,
            input_shape=(*self.img_size, 3)
        )
        
        # Freeze base model layers
        base_model.trainable = False
        
        # Add custom layers
        model = keras.Sequential([
            base_model,
            layers.GlobalAveragePooling2D(),
            layers.Dropout(0.2),
            layers.Dense(128, activation='relu'),
            layers.Dropout(0.2),
            layers.Dense(len(self.class_names), activation='softmax')
        ])
        
        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model

    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocess image for model input
        
        Args:
            image_path: Path to image file
            
        Returns:
            Preprocessed image array
        """
        try:
            # Load image
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not load image: {image_path}")
            
            # Convert BGR to RGB
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Resize image
            img = cv2.resize(img, self.img_size)
            
            # Normalize pixel values to [0, 1]
            img = img.astype(np.float32) / 255.0
            
            return img
            
        except Exception as e:
            logger.error(f"Error preprocessing image {image_path}: {e}")
            raise

    def preprocess_image_from_bytes(self, image_bytes: bytes) -> np.ndarray:
        """
        Preprocess image from bytes data
        
        Args:
            image_bytes: Image as bytes
            
        Returns:
            Preprocessed image array
        """
        try:
            # Convert bytes to PIL Image
            img = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if necessary
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Convert to numpy array
            img = np.array(img)
            
            # Resize image
            img = cv2.resize(img, self.img_size)
            
            # Normalize pixel values to [0, 1]
            img = img.astype(np.float32) / 255.0
            
            return img
            
        except Exception as e:
            logger.error(f"Error preprocessing image from bytes: {e}")
            raise

    def predict(self, image_path: str) -> Dict[str, float]:
        """
        Predict civic issue type from image
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with class probabilities
        """
        if self.model is None:
            raise ValueError("Model not loaded. Train or load a model first.")
        
        try:
            # Preprocess image
            img = self.preprocess_image(image_path)
            img = np.expand_dims(img, axis=0)  # Add batch dimension
            
            # Make prediction
            predictions = self.model.predict(img, verbose=0)
            
            # Convert to dictionary
            result = {}
            for i, class_name in enumerate(self.class_names):
                result[class_name] = float(predictions[0][i])
            
            # Add predicted class
            predicted_class = self.class_names[np.argmax(predictions[0])]
            result['predicted_class'] = predicted_class
            result['confidence'] = float(np.max(predictions[0]))
            
            return result
            
        except Exception as e:
            logger.error(f"Error predicting image {image_path}: {e}")
            raise

    def predict_from_bytes(self, image_bytes: bytes) -> Dict[str, float]:
        """
        Predict civic issue type from image bytes
        
        Args:
            image_bytes: Image as bytes
            
        Returns:
            Dictionary with class probabilities
        """
        if self.model is None:
            raise ValueError("Model not loaded. Train or load a model first.")
        
        try:
            # Preprocess image
            img = self.preprocess_image_from_bytes(image_bytes)
            img = np.expand_dims(img, axis=0)  # Add batch dimension
            
            # Make prediction
            predictions = self.model.predict(img, verbose=0)
            
            # Convert to dictionary
            result = {}
            for i, class_name in enumerate(self.class_names):
                result[class_name] = float(predictions[0][i])
            
            # Add predicted class
            predicted_class = self.class_names[np.argmax(predictions[0])]
            result['predicted_class'] = predicted_class
            result['confidence'] = float(np.max(predictions[0]))
            
            return result
            
        except Exception as e:
            logger.error(f"Error predicting image from bytes: {e}")
            raise

    def train_model(self, data_dir: str, epochs: int = 10, validation_split: float = 0.2):
        """
        Train the model on provided data
        
        Args:
            data_dir: Directory containing training data organized by class
            epochs: Number of training epochs
            validation_split: Fraction of data to use for validation
        """
        try:
            # Create data generators
            train_datagen = keras.preprocessing.image.ImageDataGenerator(
                rescale=1.0/255.0,
                rotation_range=20,
                width_shift_range=0.2,
                height_shift_range=0.2,
                shear_range=0.2,
                zoom_range=0.2,
                horizontal_flip=True,
                validation_split=validation_split
            )
            
            # Training data generator
            train_generator = train_datagen.flow_from_directory(
                data_dir,
                target_size=self.img_size,
                batch_size=32,
                class_mode='categorical',
                subset='training',
                classes=self.class_names
            )
            
            # Validation data generator
            validation_generator = train_datagen.flow_from_directory(
                data_dir,
                target_size=self.img_size,
                batch_size=32,
                class_mode='categorical',
                subset='validation',
                classes=self.class_names
            )
            
            # Create model
            self.model = self.create_model()
            
            # Train model
            history = self.model.fit(
                train_generator,
                epochs=epochs,
                validation_data=validation_generator,
                verbose=1
            )
            
            # Save model
            self.save_model()
            
            logger.info(f"Model training completed and saved to {self.model_path}")
            return history
            
        except Exception as e:
            logger.error(f"Error training model: {e}")
            raise

    def save_model(self):
        """Save the trained model"""
        if self.model is None:
            raise ValueError("No model to save")
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        # Save model
        self.model.save(self.model_path)
        logger.info(f"Model saved to {self.model_path}")

    def load_model(self):
        """Load a saved model"""
        try:
            self.model = keras.models.load_model(self.model_path)
            logger.info(f"Model loaded from {self.model_path}")
        except Exception as e:
            logger.error(f"Error loading model from {self.model_path}: {e}")
            raise

    def evaluate_model(self, test_data_dir: str) -> Dict[str, float]:
        """
        Evaluate model performance on test data
        
        Args:
            test_data_dir: Directory containing test data
            
        Returns:
            Dictionary with evaluation metrics
        """
        if self.model is None:
            raise ValueError("Model not loaded")
        
        try:
            # Create test data generator
            test_datagen = keras.preprocessing.image.ImageDataGenerator(rescale=1.0/255.0)
            
            test_generator = test_datagen.flow_from_directory(
                test_data_dir,
                target_size=self.img_size,
                batch_size=32,
                class_mode='categorical',
                classes=self.class_names,
                shuffle=False
            )
            
            # Evaluate model
            results = self.model.evaluate(test_generator, verbose=1)
            
            # Return metrics
            return {
                'loss': float(results[0]),
                'accuracy': float(results[1])
            }
            
        except Exception as e:
            logger.error(f"Error evaluating model: {e}")
            raise


# Global classifier instance
image_classifier = None

def get_image_classifier() -> CivicIssueImageClassifier:
    """Get or create the global image classifier instance"""
    global image_classifier
    if image_classifier is None:
        image_classifier = CivicIssueImageClassifier()
    return image_classifier

def classify_civic_issue_image(image_path: str) -> Dict[str, float]:
    """
    Convenience function to classify a civic issue image
    
    Args:
        image_path: Path to image file
        
    Returns:
        Classification results
    """
    classifier = get_image_classifier()
    return classifier.predict(image_path)

def classify_civic_issue_image_bytes(image_bytes: bytes) -> Dict[str, float]:
    """
    Convenience function to classify a civic issue image from bytes
    
    Args:
        image_bytes: Image as bytes
        
    Returns:
        Classification results
    """
    classifier = get_image_classifier()
    return classifier.predict_from_bytes(image_bytes)
