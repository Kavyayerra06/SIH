"""
Training script for all ML models in the Smart Civic Issue Reporting System
"""
import os
import sys
import argparse
import logging
from pathlib import Path

# Add the models directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'models'))

from models.image_classifier import CivicIssueImageClassifier
from models.text_classifier import CivicIssueTextClassifier
from models.audio_classifier import CivicIssueAudioClassifier

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def train_image_classifier(data_dir: str = None, epochs: int = 10):
    """
    Train the image classification model
    
    Args:
        data_dir: Directory containing training images organized by class
        epochs: Number of training epochs
    """
    logger.info("Starting image classifier training...")
    
    try:
        classifier = CivicIssueImageClassifier()
        
        if data_dir and os.path.exists(data_dir):
            logger.info(f"Training with data from: {data_dir}")
            history = classifier.train_model(data_dir, epochs=epochs)
            logger.info("Image classifier training completed successfully")
            return history
        else:
            logger.warning("No training data directory provided or doesn't exist")
            logger.info("Creating synthetic training data...")
            create_synthetic_image_data()
            
            # Train with synthetic data if available
            synthetic_dir = "../data/synthetic_images"
            if os.path.exists(synthetic_dir):
                history = classifier.train_model(synthetic_dir, epochs=epochs)
                logger.info("Image classifier training completed with synthetic data")
                return history
            else:
                logger.warning("Could not create synthetic data. Image classifier not trained.")
                return None
            
    except Exception as e:
        logger.error(f"Error training image classifier: {e}")
        raise

def train_text_classifier():
    """Train the text classification model"""
    logger.info("Starting text classifier training...")
    
    try:
        classifier = CivicIssueTextClassifier()
        classifier.train_models()
        logger.info("Text classifier training completed successfully")
        
    except Exception as e:
        logger.error(f"Error training text classifier: {e}")
        raise

def train_audio_classifier():
    """Train the audio classification model"""
    logger.info("Starting audio classifier training...")
    
    try:
        classifier = CivicIssueAudioClassifier()
        classifier.train_audio_classifier()
        logger.info("Audio classifier training completed successfully")
        
    except Exception as e:
        logger.error(f"Error training audio classifier: {e}")
        raise

def create_synthetic_image_data():
    """Create synthetic image data for training"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    import os
    
    logger.info("Creating synthetic image data...")
    
    # Create directories
    base_dir = "../data/synthetic_images"
    classes = ['pothole', 'streetlight', 'trash_bin', 'other']
    
    for class_name in classes:
        class_dir = os.path.join(base_dir, class_name)
        os.makedirs(class_dir, exist_ok=True)
    
    # Generate synthetic images
    img_size = (224, 224)
    images_per_class = 50
    
    for class_name in classes:
        for i in range(images_per_class):
            # Create a synthetic image
            img = Image.new('RGB', img_size, color='white')
            draw = ImageDraw.Draw(img)
            
            if class_name == 'pothole':
                # Draw dark oval shape
                draw.ellipse([50, 80, 170, 150], fill='black', outline='gray')
                draw.ellipse([70, 100, 150, 130], fill='darkgray')
                
            elif class_name == 'streetlight':
                # Draw streetlight pole and light
                draw.rectangle([110, 50, 115, 200], fill='gray')  # Pole
                draw.ellipse([95, 40, 130, 70], fill='yellow', outline='black')  # Light
                
            elif class_name == 'trash_bin':
                # Draw cylindrical trash bin
                draw.rectangle([80, 100, 140, 180], fill='green', outline='black')
                draw.ellipse([80, 95, 140, 110], fill='darkgreen')  # Lid
                
            else:  # other
                # Draw random shapes
                for _ in range(3):
                    x1, y1 = np.random.randint(0, 150, 2)
                    x2, y2 = x1 + np.random.randint(20, 60), y1 + np.random.randint(20, 60)
                    color = tuple(np.random.randint(0, 256, 3))
                    draw.rectangle([x1, y1, x2, y2], fill=color)
            
            # Add some noise
            pixels = np.array(img)
            noise = np.random.randint(-20, 20, pixels.shape)
            pixels = np.clip(pixels + noise, 0, 255)
            img = Image.fromarray(pixels.astype(np.uint8))
            
            # Save image
            img_path = os.path.join(base_dir, class_name, f"{class_name}_{i:03d}.jpg")
            img.save(img_path)
    
    logger.info(f"Created {images_per_class * len(classes)} synthetic images")

def evaluate_models():
    """Evaluate all trained models"""
    logger.info("Evaluating trained models...")
    
    # Test image classifier
    try:
        image_classifier = CivicIssueImageClassifier()
        if image_classifier.model is not None:
            logger.info("Image classifier is ready for inference")
        else:
            logger.warning("Image classifier model not loaded")
    except Exception as e:
        logger.error(f"Error loading image classifier: {e}")
    
    # Test text classifier
    try:
        text_classifier = CivicIssueTextClassifier()
        test_text = "There is a dangerous pothole on Main Street that needs urgent repair"
        result = text_classifier.predict(test_text)
        logger.info(f"Text classifier test result: {result['category']['predicted']}")
    except Exception as e:
        logger.error(f"Error testing text classifier: {e}")
    
    # Test audio classifier
    try:
        audio_classifier = CivicIssueAudioClassifier()
        if audio_classifier.audio_classifier is not None:
            logger.info("Audio classifier is ready for inference")
        else:
            logger.warning("Audio classifier model not loaded")
    except Exception as e:
        logger.error(f"Error loading audio classifier: {e}")

def main():
    """Main training function"""
    parser = argparse.ArgumentParser(description='Train ML models for civic issue classification')
    parser.add_argument('--model', choices=['image', 'text', 'audio', 'all'], default='all',
                        help='Which model to train')
    parser.add_argument('--image-data', type=str, help='Path to image training data directory')
    parser.add_argument('--epochs', type=int, default=10, help='Number of epochs for image training')
    parser.add_argument('--evaluate', action='store_true', help='Evaluate models after training')
    
    args = parser.parse_args()
    
    logger.info("Starting ML model training...")
    logger.info(f"Training model(s): {args.model}")
    
    try:
        if args.model in ['text', 'all']:
            train_text_classifier()
        
        if args.model in ['audio', 'all']:
            train_audio_classifier()
        
        if args.model in ['image', 'all']:
            train_image_classifier(args.image_data, args.epochs)
        
        if args.evaluate:
            evaluate_models()
        
        logger.info("Training completed successfully!")
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
