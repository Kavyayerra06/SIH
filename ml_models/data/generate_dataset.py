"""
Data generation script for creating example datasets
Generates synthetic data for training and testing ML models
"""
import os
import json
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import random
import logging
from typing import List, Dict
import wave
import struct

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatasetGenerator:
    def __init__(self, output_dir: str = "../data"):
        """
        Initialize dataset generator
        
        Args:
            output_dir: Directory to save generated datasets
        """
        self.output_dir = output_dir
        self.create_directories()

    def create_directories(self):
        """Create necessary directories for datasets"""
        directories = [
            "images/pothole",
            "images/streetlight", 
            "images/trash_bin",
            "images/other",
            "audio/speech",
            "audio/noise",
            "audio/emergency",
            "text"
        ]
        
        for directory in directories:
            os.makedirs(os.path.join(self.output_dir, directory), exist_ok=True)

    def generate_image_dataset(self, images_per_class: int = 100):
        """
        Generate synthetic image dataset
        
        Args:
            images_per_class: Number of images to generate per class
        """
        logger.info(f"Generating {images_per_class} images per class...")
        
        classes = ['pothole', 'streetlight', 'trash_bin', 'other']
        img_size = (224, 224)
        
        for class_name in classes:
            logger.info(f"Generating {class_name} images...")
            
            for i in range(images_per_class):
                img = self._create_synthetic_image(class_name, img_size)
                
                # Save image
                img_path = os.path.join(
                    self.output_dir, 
                    "images", 
                    class_name, 
                    f"{class_name}_{i:04d}.jpg"
                )
                img.save(img_path, quality=85)
        
        logger.info("Image dataset generation completed")

    def _create_synthetic_image(self, class_name: str, img_size: tuple) -> Image.Image:
        """Create a synthetic image for the given class"""
        # Create base image with random background
        bg_color = tuple(np.random.randint(100, 200, 3))
        img = Image.new('RGB', img_size, color=bg_color)
        draw = ImageDraw.Draw(img)
        
        if class_name == 'pothole':
            # Draw pothole with irregular shape
            center_x, center_y = img_size[0] // 2, img_size[1] // 2
            
            # Main pothole shape
            for _ in range(random.randint(2, 4)):
                offset_x = random.randint(-50, 50)
                offset_y = random.randint(-50, 50)
                size = random.randint(30, 80)
                
                x1 = center_x + offset_x - size // 2
                y1 = center_y + offset_y - size // 2
                x2 = x1 + size
                y2 = y1 + size
                
                # Dark pothole
                draw.ellipse([x1, y1, x2, y2], 
                           fill=tuple(np.random.randint(0, 50, 3)), 
                           outline='black')
                
                # Add some water/debris
                if random.random() > 0.5:
                    debris_size = size // 3
                    draw.ellipse([x1 + debris_size, y1 + debris_size, 
                                x2 - debris_size, y2 - debris_size],
                               fill=tuple(np.random.randint(50, 100, 3)))
        
        elif class_name == 'streetlight':
            # Draw streetlight
            pole_x = img_size[0] // 2
            pole_width = random.randint(8, 15)
            pole_height = random.randint(120, 180)
            
            # Pole
            draw.rectangle([pole_x - pole_width//2, img_size[1] - pole_height,
                          pole_x + pole_width//2, img_size[1] - 20],
                         fill='gray', outline='black')
            
            # Light fixture
            light_size = random.randint(40, 60)
            light_y = img_size[1] - pole_height - light_size
            
            # Light housing
            draw.ellipse([pole_x - light_size//2, light_y,
                         pole_x + light_size//2, light_y + light_size],
                        fill='yellow', outline='black')
            
            # Light glow effect
            if random.random() > 0.5:
                glow_size = light_size + 20
                draw.ellipse([pole_x - glow_size//2, light_y - 10,
                             pole_x + glow_size//2, light_y + light_size + 10],
                            fill=(255, 255, 200, 100))
        
        elif class_name == 'trash_bin':
            # Draw trash bin
            bin_width = random.randint(60, 100)
            bin_height = random.randint(80, 120)
            bin_x = img_size[0] // 2 - bin_width // 2
            bin_y = img_size[1] // 2 - bin_height // 2
            
            # Main bin body
            bin_color = random.choice(['green', 'blue', 'gray', 'brown'])
            color_map = {
                'green': (0, 150, 0),
                'blue': (0, 0, 150),
                'gray': (100, 100, 100),
                'brown': (139, 69, 19)
            }
            
            draw.rectangle([bin_x, bin_y, bin_x + bin_width, bin_y + bin_height],
                         fill=color_map[bin_color], outline='black')
            
            # Lid
            lid_height = bin_height // 8
            draw.ellipse([bin_x - 5, bin_y - lid_height//2,
                         bin_x + bin_width + 5, bin_y + lid_height],
                        fill=tuple(np.array(color_map[bin_color]) - 30),
                        outline='black')
            
            # Handle
            handle_size = 10
            draw.ellipse([bin_x + bin_width + 5, bin_y + bin_height//3,
                         bin_x + bin_width + 15, bin_y + 2*bin_height//3],
                        outline='black', width=3)
            
            # Overflow trash (sometimes)
            if random.random() > 0.6:
                for _ in range(random.randint(2, 5)):
                    trash_x = bin_x + random.randint(-20, bin_width + 20)
                    trash_y = bin_y - random.randint(10, 30)
                    trash_size = random.randint(5, 15)
                    trash_color = tuple(np.random.randint(0, 255, 3))
                    draw.rectangle([trash_x, trash_y, 
                                  trash_x + trash_size, trash_y + trash_size],
                                 fill=trash_color)
        
        else:  # other
            # Draw random geometric shapes
            shapes = ['rectangle', 'ellipse', 'line']
            for _ in range(random.randint(3, 8)):
                shape = random.choice(shapes)
                color = tuple(np.random.randint(0, 255, 3))
                
                x1, y1 = random.randint(0, img_size[0]//2), random.randint(0, img_size[1]//2)
                x2, y2 = random.randint(x1, img_size[0]), random.randint(y1, img_size[1])
                
                if shape == 'rectangle':
                    draw.rectangle([x1, y1, x2, y2], fill=color, outline='black')
                elif shape == 'ellipse':
                    draw.ellipse([x1, y1, x2, y2], fill=color, outline='black')
                elif shape == 'line':
                    draw.line([x1, y1, x2, y2], fill=color, width=3)
        
        # Add noise and variations
        pixels = np.array(img)
        noise = np.random.randint(-15, 15, pixels.shape)
        pixels = np.clip(pixels + noise, 0, 255)
        
        return Image.fromarray(pixels.astype(np.uint8))

    def generate_text_dataset(self, samples_per_category: int = 200):
        """
        Generate text dataset for training
        
        Args:
            samples_per_category: Number of text samples per category
        """
        logger.info(f"Generating {samples_per_category} text samples per category...")
        
        # Base templates for different categories
        templates = {
            'infrastructure': {
                'pothole': [
                    "There is a {size} pothole on {street} that needs {urgency} repair",
                    "Dangerous pothole causing {damage} on {street}",
                    "Road damage with {size} hole affecting traffic on {street}",
                    "Pothole {size} making driving {condition} on {street}"
                ],
                'streetlight': [
                    "Streetlight is {condition} on {street} creating safety concern",
                    "Broken streetlight making intersection {safety_level} at night",
                    "Light pole {issue} needs {urgency} attention on {street}",
                    "Street lighting {problem} affecting visibility on {street}"
                ],
                'traffic': [
                    "Traffic light {issue} causing {problem} at {intersection}",
                    "Stop sign {condition} at {intersection}",
                    "Road signs {issue} on {street} need replacement"
                ]
            },
            'sanitation': {
                'trash_bin': [
                    "Overflowing trash bin {location} attracting {pests}",
                    "Garbage bin {condition} needs {action} at {location}",
                    "Waste container {problem} creating {issue} near {location}",
                    "Trash collection {issue} at {location}"
                ],
                'dumping': [
                    "Illegal dumping {location} creating health hazard",
                    "Waste disposal problem {location} needs immediate cleanup",
                    "Garbage scattered {location} attracting pests"
                ]
            },
            'safety': [
                "Dangerous {condition} at {location} needs immediate attention",
                "Safety hazard with {issue} affecting {area}",
                "Security concern {location} requires urgent response",
                "Unsafe condition {problem} at {location}"
            ],
            'environment': [
                "Environmental issue with {problem} affecting {area}",
                "Pollution concern {type} in {location}",
                "Air quality problem from {source} near {location}",
                "Water contamination {location} needs investigation"
            ]
        }
        
        # Replacement words
        replacements = {
            'size': ['small', 'large', 'huge', 'deep', 'wide', 'massive'],
            'street': ['Main Street', 'Oak Avenue', 'First Street', 'Park Road', 'Center Boulevard'],
            'urgency': ['immediate', 'urgent', 'quick', 'prompt', 'emergency'],
            'damage': ['car damage', 'tire damage', 'vehicle problems', 'accidents'],
            'condition': ['out', 'broken', 'flickering', 'damaged', 'not working'],
            'safety_level': ['dangerous', 'unsafe', 'hazardous', 'risky'],
            'issue': ['malfunctioning', 'broken', 'damaged', 'not working'],
            'problem': ['delays', 'confusion', 'accidents', 'traffic jams'],
            'intersection': ['Main and Oak', 'First and Center', 'Park and Oak'],
            'location': ['on the corner', 'near the school', 'by the park', 'downtown'],
            'pests': ['rats', 'flies', 'insects', 'animals'],
            'action': ['emptying', 'repair', 'replacement', 'cleaning'],
            'area': ['residents', 'pedestrians', 'the community', 'local businesses'],
            'type': ['noise', 'air', 'water', 'chemical'],
            'source': ['construction', 'factory', 'traffic', 'industrial activity']
        }
        
        # Severity and urgency labels
        severity_weights = {'low': 0.3, 'medium': 0.4, 'high': 0.2, 'critical': 0.1}
        urgency_weights = {'not_urgent': 0.3, 'moderate': 0.4, 'urgent': 0.2, 'emergency': 0.1}
        
        all_samples = []
        
        for category, subcategories in templates.items():
            if isinstance(subcategories, dict):
                for subcategory, template_list in subcategories.items():
                    for _ in range(samples_per_category // len(template_list)):
                        for template in template_list:
                            # Generate text
                            text = template
                            for placeholder, options in replacements.items():
                                if f"{{{placeholder}}}" in text:
                                    text = text.replace(f"{{{placeholder}}}", random.choice(options))
                            
                            # Assign labels
                            severity = np.random.choice(
                                list(severity_weights.keys()), 
                                p=list(severity_weights.values())
                            )
                            urgency = np.random.choice(
                                list(urgency_weights.keys()), 
                                p=list(urgency_weights.values())
                            )
                            
                            all_samples.append({
                                'text': text,
                                'category': category,
                                'subcategory': subcategory,
                                'severity': severity,
                                'urgency': urgency
                            })
            else:
                for _ in range(samples_per_category):
                    for template in subcategories:
                        # Generate text
                        text = template
                        for placeholder, options in replacements.items():
                            if f"{{{placeholder}}}" in text:
                                text = text.replace(f"{{{placeholder}}}", random.choice(options))
                        
                        # Assign labels
                        severity = np.random.choice(
                            list(severity_weights.keys()), 
                            p=list(severity_weights.values())
                        )
                        urgency = np.random.choice(
                            list(urgency_weights.keys()), 
                            p=list(urgency_weights.values())
                        )
                        
                        all_samples.append({
                            'text': text,
                            'category': category,
                            'subcategory': category,
                            'severity': severity,
                            'urgency': urgency
                        })
        
        # Create DataFrame and save
        df = pd.DataFrame(all_samples)
        
        # Save as CSV
        csv_path = os.path.join(self.output_dir, "text", "civic_issues_text_dataset.csv")
        df.to_csv(csv_path, index=False)
        
        # Save as JSON
        json_path = os.path.join(self.output_dir, "text", "civic_issues_text_dataset.json")
        df.to_json(json_path, orient='records', indent=2)
        
        logger.info(f"Generated {len(all_samples)} text samples")
        logger.info(f"Text dataset saved to {csv_path} and {json_path}")

    def generate_synthetic_audio(self, duration: int = 5, sample_rate: int = 16000):
        """
        Generate synthetic audio samples
        
        Args:
            duration: Duration in seconds
            sample_rate: Audio sample rate
        """
        logger.info("Generating synthetic audio samples...")
        
        audio_types = ['speech', 'noise', 'emergency']
        samples_per_type = 20
        
        for audio_type in audio_types:
            logger.info(f"Generating {audio_type} audio samples...")
            
            for i in range(samples_per_type):
                # Generate audio data
                samples = self._create_synthetic_audio(audio_type, duration, sample_rate)
                
                # Save as WAV file
                wav_path = os.path.join(
                    self.output_dir,
                    "audio",
                    audio_type,
                    f"{audio_type}_{i:03d}.wav"
                )
                
                self._save_wav_file(wav_path, samples, sample_rate)
        
        logger.info("Audio dataset generation completed")

    def _create_synthetic_audio(self, audio_type: str, duration: int, sample_rate: int) -> np.ndarray:
        """Create synthetic audio for the given type"""
        t = np.linspace(0, duration, duration * sample_rate)
        
        if audio_type == 'speech':
            # Simulate speech with varying frequency components
            speech = np.zeros_like(t)
            for freq in [200, 400, 800, 1600]:
                amplitude = np.random.uniform(0.1, 0.3)
                speech += amplitude * np.sin(2 * np.pi * freq * t) * np.random.uniform(0.5, 1.0, len(t))
            
            # Add speech-like modulation
            modulation = 0.5 * (1 + np.sin(2 * np.pi * 5 * t))
            speech *= modulation
            
            return speech * 0.3
        
        elif audio_type == 'noise':
            # Generate different types of noise
            noise_type = random.choice(['white', 'pink', 'brown'])
            
            if noise_type == 'white':
                return np.random.normal(0, 0.1, len(t))
            elif noise_type == 'pink':
                # Simple pink noise approximation
                white = np.random.normal(0, 1, len(t))
                # Apply simple low-pass filter
                pink = np.convolve(white, [0.1, 0.2, 0.4, 0.2, 0.1], mode='same')
                return pink * 0.1
            else:  # brown
                # Brown noise (random walk)
                brown = np.cumsum(np.random.normal(0, 0.01, len(t)))
                return brown / np.max(np.abs(brown)) * 0.1
        
        elif audio_type == 'emergency':
            # Generate siren-like sounds
            base_freq = random.choice([400, 800, 1000])
            sweep_rate = random.uniform(2, 5)
            
            # Create frequency sweep
            freq_sweep = base_freq + 200 * np.sin(2 * np.pi * sweep_rate * t)
            emergency = np.sin(2 * np.pi * freq_sweep * t)
            
            # Add amplitude modulation
            amp_mod = 0.5 * (1 + np.sin(2 * np.pi * 0.5 * t))
            emergency *= amp_mod
            
            return emergency * 0.4
        
        return np.zeros_like(t)

    def _save_wav_file(self, filename: str, samples: np.ndarray, sample_rate: int):
        """Save audio samples as WAV file"""
        # Convert to 16-bit integers
        samples_int = np.int16(samples * 32767)
        
        with wave.open(filename, 'w') as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 2 bytes per sample
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(samples_int.tobytes())

    def generate_all_datasets(self):
        """Generate all datasets"""
        logger.info("Starting generation of all datasets...")
        
        self.generate_image_dataset(images_per_class=100)
        self.generate_text_dataset(samples_per_category=200)
        self.generate_synthetic_audio(duration=5)
        
        # Generate metadata file
        metadata = {
            "dataset_info": {
                "name": "Smart Civic Issue Reporting Dataset",
                "version": "1.0",
                "description": "Synthetic dataset for training civic issue classification models",
                "categories": {
                    "images": ["pothole", "streetlight", "trash_bin", "other"],
                    "text": ["infrastructure", "sanitation", "safety", "environment", "other"],
                    "audio": ["speech", "noise", "emergency"]
                }
            },
            "statistics": {
                "total_images": 400,
                "total_text_samples": "~800",
                "total_audio_samples": 60
            }
        }
        
        metadata_path = os.path.join(self.output_dir, "dataset_metadata.json")
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info("All datasets generated successfully!")
        logger.info(f"Dataset metadata saved to {metadata_path}")


def main():
    """Main function to generate datasets"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate synthetic datasets for ML training')
    parser.add_argument('--output-dir', default='../data', help='Output directory for datasets')
    parser.add_argument('--dataset', choices=['images', 'text', 'audio', 'all'], default='all',
                        help='Which dataset to generate')
    parser.add_argument('--images-per-class', type=int, default=100,
                        help='Number of images per class')
    parser.add_argument('--text-samples', type=int, default=200,
                        help='Number of text samples per category')
    
    args = parser.parse_args()
    
    generator = DatasetGenerator(args.output_dir)
    
    if args.dataset in ['images', 'all']:
        generator.generate_image_dataset(args.images_per_class)
    
    if args.dataset in ['text', 'all']:
        generator.generate_text_dataset(args.text_samples)
    
    if args.dataset in ['audio', 'all']:
        generator.generate_synthetic_audio()
    
    if args.dataset == 'all':
        generator.generate_all_datasets()

if __name__ == "__main__":
    main()
