"""
Audio/Voice Classification Model for Civic Issue Detection
Processes audio recordings and extracts speech for text classification
Includes speech-to-text conversion and audio feature analysis
"""
import os
import numpy as np
import tempfile
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Tuple, Optional
import logging
import io

# Optional audio processing libraries
try:
    import librosa
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False
    logging.warning("librosa not available - audio feature extraction will be limited")

try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    logging.warning("speech_recognition not available - speech-to-text will be disabled")

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    logging.warning("pydub not available - audio conversion will be limited")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CivicIssueAudioClassifier:
    def __init__(self, model_dir: str = "models"):
        """
        Initialize the audio classifier
        
        Args:
            model_dir: Directory to save/load models
        """
        self.model_dir = model_dir
        self.recognizer = sr.Recognizer() if SPEECH_RECOGNITION_AVAILABLE else None
        self.audio_classifier = None
        self.scaler = None
        
        # Audio classification categories
        self.audio_classes = ['speech', 'noise', 'emergency', 'construction', 'traffic']
        
        # Check dependencies
        if not LIBROSA_AVAILABLE:
            logger.warning("Librosa not available - audio feature extraction disabled")
        if not SPEECH_RECOGNITION_AVAILABLE:
            logger.warning("Speech recognition not available - speech-to-text disabled")
        if not PYDUB_AVAILABLE:
            logger.warning("Pydub not available - audio conversion disabled")
        
        # Load models if they exist
        self.load_models()

    def convert_to_wav(self, audio_file_path: str) -> str:
        """
        Convert audio file to WAV format for processing
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            Path to converted WAV file
        """
        if not PYDUB_AVAILABLE:
            logger.error("Pydub not available - cannot convert audio files")
            return audio_file_path
            
        try:
            # Load audio file
            audio = AudioSegment.from_file(audio_file_path)
            
            # Convert to mono and set sample rate
            audio = audio.set_channels(1).set_frame_rate(16000)
            
            # Create temporary WAV file
            temp_wav = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            audio.export(temp_wav.name, format='wav')
            
            return temp_wav.name
            
        except Exception as e:
            logger.error(f"Error converting audio file: {e}")
            raise

    def extract_audio_features(self, audio_file_path: str) -> np.ndarray:
        """
        Extract audio features for classification
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            Feature vector
        """
        if not LIBROSA_AVAILABLE:
            logger.error("Librosa not available - cannot extract audio features")
            # Return dummy features for compatibility
            return np.zeros(39)  # Standard feature size
            
        try:
            # Load audio file
            y, sr = librosa.load(audio_file_path, sr=16000)
            
            # Extract features
            features = []
            
            # 1. Zero Crossing Rate
            zcr = np.mean(librosa.feature.zero_crossing_rate(y))
            features.append(zcr)
            
            # 2. Spectral Centroid
            spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
            features.append(spectral_centroid)
            
            # 3. Spectral Rolloff
            spectral_rolloff = np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr))
            features.append(spectral_rolloff)
            
            # 4. MFCC features (first 13 coefficients)
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            mfcc_means = np.mean(mfccs, axis=1)
            features.extend(mfcc_means)
            
            # 5. Chroma features
            chroma = librosa.feature.chroma(y=y, sr=sr)
            chroma_means = np.mean(chroma, axis=1)
            features.extend(chroma_means)
            
            # 6. Spectral Contrast
            contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
            contrast_means = np.mean(contrast, axis=1)
            features.extend(contrast_means)
            
            # 7. Tonnetz features
            tonnetz = librosa.feature.tonnetz(y=y, sr=sr)
            tonnetz_means = np.mean(tonnetz, axis=1)
            features.extend(tonnetz_means)
            
            # 8. RMS Energy
            rms = np.mean(librosa.feature.rms(y=y))
            features.append(rms)
            
            # 9. Tempo
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            features.append(tempo)
            
            return np.array(features)
            
        except Exception as e:
            logger.error(f"Error extracting audio features: {e}")
            raise

    def speech_to_text(self, audio_file_path: str) -> Dict[str, any]:
        """
        Convert speech to text using speech recognition
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            Dictionary with transcription results
        """
        try:
            # Convert to WAV if necessary
            if not audio_file_path.endswith('.wav'):
                wav_path = self.convert_to_wav(audio_file_path)
            else:
                wav_path = audio_file_path
            
            # Load audio file
            with sr.AudioFile(wav_path) as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
                # Record audio
                audio = self.recognizer.record(source)
            
            # Clean up temporary file if created
            if wav_path != audio_file_path and os.path.exists(wav_path):
                os.unlink(wav_path)
            
            # Try multiple recognition engines
            results = {
                'transcription': None,
                'confidence': 0.0,
                'language': 'en-US',
                'engine_used': None,
                'success': False
            }
            
            # Try Google Speech Recognition
            try:
                text = self.recognizer.recognize_google(audio, language='en-US')
                results.update({
                    'transcription': text,
                    'confidence': 0.8,  # Google doesn't provide confidence
                    'engine_used': 'google',
                    'success': True
                })
                return results
            except sr.UnknownValueError:
                logger.warning("Google Speech Recognition could not understand audio")
            except sr.RequestError as e:
                logger.warning(f"Google Speech Recognition error: {e}")
            
            # Try Sphinx as fallback (offline)
            try:
                text = self.recognizer.recognize_sphinx(audio)
                results.update({
                    'transcription': text,
                    'confidence': 0.6,  # Lower confidence for offline recognition
                    'engine_used': 'sphinx',
                    'success': True
                })
                return results
            except sr.UnknownValueError:
                logger.warning("Sphinx could not understand audio")
            except sr.RequestError as e:
                logger.warning(f"Sphinx error: {e}")
            
            # If all engines fail
            results['transcription'] = "Could not transcribe audio"
            return results
            
        except Exception as e:
            logger.error(f"Error in speech to text conversion: {e}")
            return {
                'transcription': f"Error: {str(e)}",
                'confidence': 0.0,
                'language': 'en-US',
                'engine_used': None,
                'success': False
            }

    def analyze_audio_quality(self, audio_file_path: str) -> Dict[str, float]:
        """
        Analyze audio quality metrics
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            Dictionary with quality metrics
        """
        try:
            # Load audio
            y, sr = librosa.load(audio_file_path, sr=16000)
            
            # Calculate quality metrics
            duration = len(y) / sr
            rms_energy = np.mean(librosa.feature.rms(y=y))
            zcr = np.mean(librosa.feature.zero_crossing_rate(y))
            
            # Estimate SNR (simple approximation)
            # Calculate signal power vs noise floor
            signal_power = np.mean(y ** 2)
            noise_floor = np.percentile(y ** 2, 10)  # Bottom 10% as noise estimate
            snr_estimate = 10 * np.log10(signal_power / (noise_floor + 1e-10))
            
            # Check for clipping
            clipping_ratio = np.sum(np.abs(y) > 0.95) / len(y)
            
            return {
                'duration_seconds': float(duration),
                'rms_energy': float(rms_energy),
                'zero_crossing_rate': float(zcr),
                'estimated_snr_db': float(snr_estimate),
                'clipping_ratio': float(clipping_ratio),
                'quality_score': float(min(1.0, max(0.0, (snr_estimate + 10) / 30)))  # Normalize to 0-1
            }
            
        except Exception as e:
            logger.error(f"Error analyzing audio quality: {e}")
            return {
                'duration_seconds': 0.0,
                'rms_energy': 0.0,
                'zero_crossing_rate': 0.0,
                'estimated_snr_db': 0.0,
                'clipping_ratio': 1.0,
                'quality_score': 0.0
            }

    def create_synthetic_training_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create synthetic training data for audio classification
        
        Returns:
            Tuple of (features, labels)
        """
        # This is a simplified synthetic dataset
        # In production, you would use real audio samples
        
        np.random.seed(42)
        n_samples_per_class = 20
        n_features = 39  # Based on extract_audio_features
        
        # Generate synthetic features for each class
        features = []
        labels = []
        
        for i, class_name in enumerate(self.audio_classes):
            # Generate features with different characteristics for each class
            if class_name == 'speech':
                # Speech: moderate values across features
                class_features = np.random.normal(0.5, 0.2, (n_samples_per_class, n_features))
            elif class_name == 'noise':
                # Noise: high zero crossing rate, low spectral features
                class_features = np.random.normal(0.3, 0.3, (n_samples_per_class, n_features))
                class_features[:, 0] = np.random.normal(0.8, 0.1, n_samples_per_class)  # High ZCR
            elif class_name == 'emergency':
                # Emergency sounds: high energy, high spectral features
                class_features = np.random.normal(0.7, 0.2, (n_samples_per_class, n_features))
            elif class_name == 'construction':
                # Construction: high RMS, variable spectral content
                class_features = np.random.normal(0.6, 0.3, (n_samples_per_class, n_features))
                class_features[:, -2] = np.random.normal(0.8, 0.1, n_samples_per_class)  # High RMS
            elif class_name == 'traffic':
                # Traffic: consistent low-frequency content
                class_features = np.random.normal(0.4, 0.2, (n_samples_per_class, n_features))
            
            # Ensure features are in valid range [0, 1]
            class_features = np.clip(class_features, 0, 1)
            
            features.append(class_features)
            labels.extend([i] * n_samples_per_class)
        
        features = np.vstack(features)
        labels = np.array(labels)
        
        return features, labels

    def train_audio_classifier(self):
        """Train the audio classification model"""
        try:
            logger.info("Creating synthetic training data for audio classifier...")
            X, y = self.create_synthetic_training_data()
            
            # Scale features
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
            
            # Train classifier
            self.audio_classifier = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                max_depth=10
            )
            self.audio_classifier.fit(X_scaled, y)
            
            # Calculate accuracy
            accuracy = self.audio_classifier.score(X_scaled, y)
            logger.info(f"Audio classifier training accuracy: {accuracy:.3f}")
            
            # Save models
            self.save_models()
            
        except Exception as e:
            logger.error(f"Error training audio classifier: {e}")
            raise

    def classify_audio(self, audio_file_path: str) -> Dict[str, any]:
        """
        Classify audio file and extract information
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            Dictionary with classification results
        """
        try:
            # Extract audio features
            features = self.extract_audio_features(audio_file_path)
            
            # Analyze audio quality
            quality_metrics = self.analyze_audio_quality(audio_file_path)
            
            # Classify audio type if model is available
            audio_type_prediction = None
            if self.audio_classifier is not None and self.scaler is not None:
                features_scaled = self.scaler.transform(features.reshape(1, -1))
                prediction = self.audio_classifier.predict(features_scaled)[0]
                probabilities = self.audio_classifier.predict_proba(features_scaled)[0]
                
                audio_type_prediction = {
                    'predicted_class': self.audio_classes[prediction],
                    'confidence': float(max(probabilities)),
                    'probabilities': {
                        cls: float(prob) for cls, prob in zip(self.audio_classes, probabilities)
                    }
                }
            
            # Convert speech to text
            speech_result = self.speech_to_text(audio_file_path)
            
            return {
                'audio_classification': audio_type_prediction,
                'speech_to_text': speech_result,
                'quality_metrics': quality_metrics,
                'features': features.tolist()
            }
            
        except Exception as e:
            logger.error(f"Error classifying audio: {e}")
            raise

    def save_models(self):
        """Save trained models"""
        try:
            os.makedirs(self.model_dir, exist_ok=True)
            
            if self.audio_classifier is not None:
                joblib.dump(self.audio_classifier, os.path.join(self.model_dir, 'audio_classifier.pkl'))
            
            if self.scaler is not None:
                joblib.dump(self.scaler, os.path.join(self.model_dir, 'audio_scaler.pkl'))
            
            logger.info("Audio classification models saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving audio models: {e}")
            raise

    def load_models(self):
        """Load saved models"""
        try:
            classifier_path = os.path.join(self.model_dir, 'audio_classifier.pkl')
            scaler_path = os.path.join(self.model_dir, 'audio_scaler.pkl')
            
            if os.path.exists(classifier_path):
                self.audio_classifier = joblib.load(classifier_path)
                logger.info("Audio classifier loaded successfully")
            
            if os.path.exists(scaler_path):
                self.scaler = joblib.load(scaler_path)
                logger.info("Audio scaler loaded successfully")
                
        except Exception as e:
            logger.error(f"Error loading audio models: {e}")


# Global audio classifier instance
audio_classifier = None

def get_audio_classifier() -> CivicIssueAudioClassifier:
    """Get or create the global audio classifier instance"""
    global audio_classifier
    if audio_classifier is None:
        audio_classifier = CivicIssueAudioClassifier()
        # Train model if not already trained
        if audio_classifier.audio_classifier is None:
            logger.info("Training audio classification model...")
            audio_classifier.train_audio_classifier()
    return audio_classifier

def classify_civic_issue_audio(audio_file_path: str) -> Dict[str, any]:
    """
    Convenience function to classify civic issue audio
    
    Args:
        audio_file_path: Path to audio file
        
    Returns:
        Classification results with speech-to-text and audio analysis
    """
    classifier = get_audio_classifier()
    return classifier.classify_audio(audio_file_path)
