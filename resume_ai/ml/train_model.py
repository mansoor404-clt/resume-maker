"""
ML Model Training and Management
KNN-based template recommendation system with TF-IDF vectorization
"""

import pickle
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import KNeighborsClassifier
import os
import logging

logger = logging.getLogger(__name__)

class ResumeMLModel:
    """Machine Learning model for resume template recommendations"""
    
    def __init__(self, model_dir='ml'):
        self.model_dir = model_dir
        self.vectorizer = None
        self.classifier = None
        self.is_trained = False
        
        # Create model directory if it doesn't exist
        if not os.path.exists(model_dir):
            os.makedirs(model_dir)
    
    def prepare_training_data(self):
        """Prepare training data for the model"""
        
        # Sample training profiles with corresponding template types
        training_profiles = [
            # Tech-focused roles
            "python javascript react nodejs tensorflow machine learning aws docker kubernetes backend frontend fullstack",
            "java spring boot enterprise microservices sql nosql cloud architecture devops",
            "data scientist machine learning python pandas numpy scikit-learn deep learning neural networks",
            "frontend developer react vue angular typescript css responsive design ui ux",
            
            # Business/Management roles
            "product manager strategy leadership roadmap analytics business development agile scrum",
            "project manager coordination timeline budget resource planning stakeholder management",
            "business analyst requirements documentation process improvement data analysis",
            "sales executive negotiations relationship management crm revenue growth",
            
            # Creative roles
            "graphic designer ui design figma adobe creative suite branding visual communication",
            "ux designer wireframing prototyping user research usability testing interaction design",
            "content writer copywriting seo marketing blog storytelling communication",
            "video editor premiere pro after effects motion graphics production",
            
            # Finance/Analysis roles
            "financial analyst excel vba financial modeling forecasting investment analysis",
            "accountant audit compliance tax accounting entries reconciliation",
            "business analyst sql python statistics data mining reporting",
            "risk manager compliance regulation risk assessment mitigation",
            
            # HR/Admin roles
            "human resources recruiter talent acquisition training development employee relations",
            "executive assistant administrative management calendar organization coordination",
            "office manager operations facilities vendor management scheduling",
            "recruiter sourcing candidate screening interviews onboarding"
        ]
        
        # Corresponding template categories (0-4)
        labels = [
            0, 0, 0, 0,  # Tech templates
            1, 1, 1, 1,  # Business templates
            2, 2, 2, 2,  # Creative templates
            3, 3, 3, 3,  # Finance templates
            4, 4, 4, 4   # HR/Admin templates
        ]
        
        return training_profiles, labels
    
    def train(self):
        """Train the ML model"""
        try:
            training_data, labels = self.prepare_training_data()
            
            # Initialize TF-IDF Vectorizer
            self.vectorizer = TfidfVectorizer(
                max_features=100,
                stop_words='english',
                lowercase=True,
                analyzer='word',
                ngram_range=(1, 2)
            )
            
            # Vectorize training data
            X_train = self.vectorizer.fit_transform(training_data)
            
            # Initialize and train KNN classifier
            self.classifier = KNeighborsClassifier(
                n_neighbors=3,
                weights='distance',
                algorithm='auto'
            )
            self.classifier.fit(X_train, labels)
            
            self.is_trained = True
            logger.info("ML model trained successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error training model: {e}")
            return False
    
    def save_model(self):
        """Save trained model to disk"""
        try:
            if not self.is_trained:
                logger.warning("Model not trained yet")
                return False
            
            # Save vectorizer
            with open(os.path.join(self.model_dir, 'vectorizer.pkl'), 'wb') as f:
                pickle.dump(self.vectorizer, f)
            
            # Save classifier
            with open(os.path.join(self.model_dir, 'classifier.pkl'), 'wb') as f:
                pickle.dump(self.classifier, f)
            
            logger.info("Models saved successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error saving models: {e}")
            return False
    
    def load_model(self):
        """Load trained model from disk"""
        try:
            vectorizer_path = os.path.join(self.model_dir, 'vectorizer.pkl')
            classifier_path = os.path.join(self.model_dir, 'classifier.pkl')
            
            if not os.path.exists(vectorizer_path) or not os.path.exists(classifier_path):
                logger.warning("Model files not found, training new model")
                self.train()
                self.save_model()
                return True
            
            with open(vectorizer_path, 'rb') as f:
                self.vectorizer = pickle.load(f)
            
            with open(classifier_path, 'rb') as f:
                self.classifier = pickle.load(f)
            
            self.is_trained = True
            logger.info("Models loaded successfully")
            return True
        
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            self.train()
            self.save_model()
            return True
    
    def predict_templates(self, user_profile):
        """Predict recommended templates based on user profile"""
        try:
            if not self.is_trained:
                self.load_model()
            
            # Convert profile to string
            profile_text = self._profile_to_text(user_profile)
            
            # Vectorize the profile
            X = self.vectorizer.transform([profile_text])
            
            # Get prediction
            prediction = self.classifier.predict(X)[0]
            distances, indices = self.classifier.kneighbors(X)
            
            # Map predictions to template names
            template_map = {
                0: ['modern', 'tech', 'creative'],
                1: ['classic', 'business', 'executive'],
                2: ['creative', 'modern', 'minimal'],
                3: ['minimal', 'professional', 'classic'],
                4: ['business', 'professional', 'classic']
            }
            
            recommended_templates = template_map.get(prediction, ['modern', 'classic', 'minimal'])
            
            logger.info(f"Templates recommended: {recommended_templates}")
            return recommended_templates
        
        except Exception as e:
            logger.error(f"Error predicting templates: {e}")
            return ['modern', 'classic', 'minimal']
    
    def _profile_to_text(self, profile):
        """Convert user profile dictionary to text"""
        text_parts = []
        
        if isinstance(profile, dict):
            # Extract relevant fields
            if 'role' in profile:
                text_parts.append(str(profile['role']))
            if 'skills' in profile:
                if isinstance(profile['skills'], list):
                    text_parts.append(' '.join(profile['skills']))
                else:
                    text_parts.append(str(profile['skills']))
            if 'experience_level' in profile:
                text_parts.append(str(profile['experience_level']))
            if 'education' in profile:
                text_parts.append(str(profile['education']))
            if 'industry' in profile:
                text_parts.append(str(profile['industry']))
        
        return ' '.join(text_parts).lower()


# Initialize and train model on module import
if __name__ == '__main__':
    model = ResumeMLModel()
    model.train()
    model.save_model()
    
    # Test prediction
    test_profile = {
        'role': 'Software Engineer',
        'skills': ['Python', 'JavaScript', 'React', 'Node.js'],
        'experience_level': 'mid-level',
        'education': 'Bachelor in Computer Science'
    }
    
    recommendations = model.predict_templates(test_profile)
    print(f"Recommended templates: {recommendations}")
