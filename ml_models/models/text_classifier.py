"""
Text Classification Model for Civic Issue Metadata Extraction
Classifies text descriptions and extracts metadata like severity, urgency, location details
"""
import os
import re
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from typing import List, Dict, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download NLTK data if not already present
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/stopwords')
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('punkt')
    nltk.download('stopwords')
    nltk.download('wordnet')
    nltk.download('punkt_tab')  # For newer NLTK versions

class CivicIssueTextClassifier:
    def __init__(self, model_dir: str = "models"):
        """
        Initialize the text classifier
        
        Args:
            model_dir: Directory to save/load models
        """
        self.model_dir = model_dir
        self.vectorizer = None
        self.severity_model = None
        self.urgency_model = None
        self.category_model = None
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        # Define classes
        self.severity_classes = ['low', 'medium', 'high', 'critical']
        self.urgency_classes = ['not_urgent', 'moderate', 'urgent', 'emergency']
        self.category_classes = ['infrastructure', 'sanitation', 'safety', 'environment', 'other']
        
        # Load models if they exist
        self.load_models()

    def preprocess_text(self, text: str) -> str:
        """
        Preprocess text for classification
        
        Args:
            text: Raw text input
            
        Returns:
            Preprocessed text
        """
        try:
            # Convert to lowercase
            text = text.lower()
            
            # Remove special characters and digits
            text = re.sub(r'[^a-zA-Z\s]', '', text)
            
            # Tokenize
            tokens = word_tokenize(text)
            
            # Remove stopwords and lemmatize
            tokens = [
                self.lemmatizer.lemmatize(token)
                for token in tokens
                if token not in self.stop_words and len(token) > 2
            ]
            
            return ' '.join(tokens)
            
        except Exception as e:
            logger.error(f"Error preprocessing text: {e}")
            return text

    def extract_keywords(self, text: str) -> Dict[str, List[str]]:
        """
        Extract keywords and indicators from text
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with extracted keywords
        """
        text_lower = text.lower()
        
        # Severity indicators
        severity_keywords = {
            'critical': ['dangerous', 'hazardous', 'emergency', 'critical', 'severe', 'life-threatening'],
            'high': ['major', 'serious', 'significant', 'important', 'bad', 'worst'],
            'medium': ['moderate', 'concerning', 'noticeable', 'problem', 'issue'],
            'low': ['minor', 'small', 'slight', 'little', 'barely']
        }
        
        # Urgency indicators
        urgency_keywords = {
            'emergency': ['immediately', 'urgent', 'asap', 'emergency', 'now', 'right away'],
            'urgent': ['soon', 'quickly', 'fast', 'urgent', 'priority'],
            'moderate': ['eventually', 'when possible', 'moderate'],
            'not_urgent': ['whenever', 'no rush', 'later', 'eventually']
        }
        
        # Category indicators
        category_keywords = {
            'infrastructure': ['road', 'pothole', 'bridge', 'sidewalk', 'pavement', 'streetlight', 'traffic'],
            'sanitation': ['trash', 'garbage', 'waste', 'bin', 'dump', 'dirty', 'smell'],
            'safety': ['dangerous', 'unsafe', 'security', 'crime', 'accident', 'hazard'],
            'environment': ['pollution', 'noise', 'air', 'water', 'tree', 'park', 'green']
        }
        
        extracted = {
            'severity_indicators': [],
            'urgency_indicators': [],
            'category_indicators': []
        }
        
        # Find matching keywords
        for severity, keywords in severity_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    extracted['severity_indicators'].append(f"{severity}:{keyword}")
        
        for urgency, keywords in urgency_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    extracted['urgency_indicators'].append(f"{urgency}:{keyword}")
        
        for category, keywords in category_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    extracted['category_indicators'].append(f"{category}:{keyword}")
        
        return extracted

    def create_training_data(self) -> pd.DataFrame:
        """
        Create synthetic training data for the classifiers
        """
        # Sample training data
        training_samples = [
            # Infrastructure issues
            ("The pothole on Main Street is getting bigger every day", "infrastructure", "medium", "moderate"),
            ("Dangerous pothole causing car damage needs immediate repair", "infrastructure", "high", "urgent"),
            ("Streetlight is out making intersection unsafe at night", "infrastructure", "high", "urgent"),
            ("Small crack in sidewalk near park entrance", "infrastructure", "low", "not_urgent"),
            ("Major bridge damage causing traffic delays", "infrastructure", "critical", "emergency"),
            
            # Sanitation issues
            ("Overflowing trash bin attracting rats and smells terrible", "sanitation", "high", "urgent"),
            ("Garbage scattered around bus stop", "sanitation", "medium", "moderate"),
            ("Waste bin needs emptying", "sanitation", "low", "not_urgent"),
            ("Illegal dumping creating health hazard", "sanitation", "critical", "emergency"),
            ("Dirty public restroom facility", "sanitation", "medium", "moderate"),
            
            # Safety issues
            ("Dangerous intersection with no stop sign", "safety", "critical", "emergency"),
            ("Broken fence at school playground", "safety", "high", "urgent"),
            ("Poor lighting in parking area", "safety", "medium", "moderate"),
            ("Loose handrail on stairs", "safety", "medium", "urgent"),
            ("Vandalism in public park", "safety", "low", "moderate"),
            
            # Environment issues
            ("Noise pollution from construction all night", "environment", "medium", "moderate"),
            ("Air pollution from factory affecting residents", "environment", "high", "urgent"),
            ("Dead tree falling on power lines", "environment", "critical", "emergency"),
            ("Overgrown bushes blocking view", "environment", "low", "not_urgent"),
            ("Water leak creating flooding", "environment", "high", "urgent"),
            
            # Other issues
            ("General maintenance needed for public facility", "other", "low", "not_urgent"),
            ("Parking meter not working properly", "other", "low", "moderate"),
            ("Public WiFi connection problems", "other", "low", "not_urgent"),
        ]
        
        # Create DataFrame
        df = pd.DataFrame(training_samples, columns=['text', 'category', 'severity', 'urgency'])
        
        # Expand with variations
        expanded_data = []
        variations = [
            " - needs attention",
            " - please fix soon",
            " - this is a problem",
            " - affecting many people",
            " - getting worse"
        ]
        
        for _, row in df.iterrows():
            expanded_data.append(row.to_dict())
            for variation in variations:
                new_row = row.copy()
                new_row['text'] = row['text'] + variation
                expanded_data.append(new_row.to_dict())
        
        return pd.DataFrame(expanded_data)

    def train_models(self):
        """
        Train all classification models
        """
        try:
            logger.info("Creating training data...")
            df = self.create_training_data()
            
            # Preprocess text
            df['processed_text'] = df['text'].apply(self.preprocess_text)
            
            # Create TF-IDF vectorizer
            self.vectorizer = TfidfVectorizer(
                max_features=1000,
                ngram_range=(1, 2),
                min_df=1,
                max_df=0.95
            )
            
            # Fit vectorizer on all text
            X = self.vectorizer.fit_transform(df['processed_text'])
            
            # Train category classifier
            logger.info("Training category classifier...")
            self.category_model = LogisticRegression(random_state=42, max_iter=1000)
            self.category_model.fit(X, df['category'])
            
            # Train severity classifier
            logger.info("Training severity classifier...")
            self.severity_model = LogisticRegression(random_state=42, max_iter=1000)
            self.severity_model.fit(X, df['severity'])
            
            # Train urgency classifier
            logger.info("Training urgency classifier...")
            self.urgency_model = LogisticRegression(random_state=42, max_iter=1000)
            self.urgency_model.fit(X, df['urgency'])
            
            # Save models
            self.save_models()
            
            # Print training accuracy
            category_pred = self.category_model.predict(X)
            severity_pred = self.severity_model.predict(X)
            urgency_pred = self.urgency_model.predict(X)
            
            logger.info(f"Category accuracy: {accuracy_score(df['category'], category_pred):.3f}")
            logger.info(f"Severity accuracy: {accuracy_score(df['severity'], severity_pred):.3f}")
            logger.info(f"Urgency accuracy: {accuracy_score(df['urgency'], urgency_pred):.3f}")
            
        except Exception as e:
            logger.error(f"Error training models: {e}")
            raise

    def predict(self, text: str) -> Dict[str, any]:
        """
        Predict category, severity, and urgency for given text
        
        Args:
            text: Input text description
            
        Returns:
            Dictionary with predictions and metadata
        """
        if not all([self.vectorizer, self.category_model, self.severity_model, self.urgency_model]):
            raise ValueError("Models not trained. Call train_models() first.")
        
        try:
            # Preprocess text
            processed_text = self.preprocess_text(text)
            
            # Vectorize
            X = self.vectorizer.transform([processed_text])
            
            # Make predictions
            category_pred = self.category_model.predict(X)[0]
            category_proba = self.category_model.predict_proba(X)[0]
            
            severity_pred = self.severity_model.predict(X)[0]
            severity_proba = self.severity_model.predict_proba(X)[0]
            
            urgency_pred = self.urgency_model.predict(X)[0]
            urgency_proba = self.urgency_model.predict_proba(X)[0]
            
            # Extract keywords
            keywords = self.extract_keywords(text)
            
            # Build result
            result = {
                'category': {
                    'predicted': category_pred,
                    'confidence': float(max(category_proba)),
                    'probabilities': {
                        cls: float(prob) for cls, prob in zip(self.category_classes, category_proba)
                    }
                },
                'severity': {
                    'predicted': severity_pred,
                    'confidence': float(max(severity_proba)),
                    'probabilities': {
                        cls: float(prob) for cls, prob in zip(self.severity_classes, severity_proba)
                    }
                },
                'urgency': {
                    'predicted': urgency_pred,
                    'confidence': float(max(urgency_proba)),
                    'probabilities': {
                        cls: float(prob) for cls, prob in zip(self.urgency_classes, urgency_proba)
                    }
                },
                'keywords': keywords,
                'processed_text': processed_text
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error predicting text: {e}")
            raise

    def save_models(self):
        """Save all trained models"""
        try:
            os.makedirs(self.model_dir, exist_ok=True)
            
            # Save vectorizer
            joblib.dump(self.vectorizer, os.path.join(self.model_dir, 'text_vectorizer.pkl'))
            
            # Save classifiers
            joblib.dump(self.category_model, os.path.join(self.model_dir, 'category_classifier.pkl'))
            joblib.dump(self.severity_model, os.path.join(self.model_dir, 'severity_classifier.pkl'))
            joblib.dump(self.urgency_model, os.path.join(self.model_dir, 'urgency_classifier.pkl'))
            
            logger.info("Text classification models saved successfully")
            
        except Exception as e:
            logger.error(f"Error saving models: {e}")
            raise

    def load_models(self):
        """Load saved models"""
        try:
            vectorizer_path = os.path.join(self.model_dir, 'text_vectorizer.pkl')
            category_path = os.path.join(self.model_dir, 'category_classifier.pkl')
            severity_path = os.path.join(self.model_dir, 'severity_classifier.pkl')
            urgency_path = os.path.join(self.model_dir, 'urgency_classifier.pkl')
            
            if all(os.path.exists(path) for path in [vectorizer_path, category_path, severity_path, urgency_path]):
                self.vectorizer = joblib.load(vectorizer_path)
                self.category_model = joblib.load(category_path)
                self.severity_model = joblib.load(severity_path)
                self.urgency_model = joblib.load(urgency_path)
                
                logger.info("Text classification models loaded successfully")
            else:
                logger.info("No pre-trained text models found")
                
        except Exception as e:
            logger.error(f"Error loading models: {e}")


# Global text classifier instance
text_classifier = None

def get_text_classifier() -> CivicIssueTextClassifier:
    """Get or create the global text classifier instance"""
    global text_classifier
    if text_classifier is None:
        text_classifier = CivicIssueTextClassifier()
        # Train models if not already trained
        if not all([text_classifier.vectorizer, text_classifier.category_model]):
            logger.info("Training text classification models...")
            text_classifier.train_models()
    return text_classifier

def classify_civic_issue_text(text: str) -> Dict[str, any]:
    """
    Convenience function to classify civic issue text
    
    Args:
        text: Description text
        
    Returns:
        Classification results with category, severity, urgency
    """
    classifier = get_text_classifier()
    return classifier.predict(text)
