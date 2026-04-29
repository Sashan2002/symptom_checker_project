"""
Machine Learning Module
Handles model training, saving, loading, and prediction using Random Forest + TF-IDF
"""

import os
import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder

# Add parent to path
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nlp.processor import get_processor

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models')
MODEL_PATH = os.path.join(MODEL_DIR, 'rf_model.pkl')
VECTORIZER_PATH = os.path.join(MODEL_DIR, 'tfidf_vectorizer.pkl')
ENCODER_PATH = os.path.join(MODEL_DIR, 'label_encoder.pkl')
META_PATH = os.path.join(MODEL_DIR, 'disease_meta.pkl')


class SymptomChecker:
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.encoder = None
        self.disease_meta = {}  # {disease: {severity, specialist}}
        self.nlp = get_processor()
        os.makedirs(MODEL_DIR, exist_ok=True)

    def load_dataset(self, csv_path: str) -> pd.DataFrame:
        """Load and validate the symptoms dataset"""
        df = pd.read_csv(csv_path)
        required_cols = ['disease', 'symptoms', 'severity', 'specialist']
        for col in required_cols:
            if col not in df.columns:
                raise ValueError(f"Missing column: {col}")
        return df

    def preprocess_dataset(self, df: pd.DataFrame):
        """Apply NLP preprocessing to all symptom rows"""
        df['processed_symptoms'] = df['symptoms'].apply(self.nlp.process)
        return df

    def train(self, csv_path: str) -> dict:
        """Full training pipeline"""
        print("[INFO] Loading dataset...")
        df = self.load_dataset(csv_path)

        print("[INFO] Preprocessing symptoms with NLP...")
        df = self.preprocess_dataset(df)

        # Build disease metadata
        for _, row in df.iterrows():
            self.disease_meta[row['disease']] = {
                'severity': row['severity'],
                'specialist': row['specialist']
            }

        X = df['processed_symptoms'].values
        y = df['disease'].values

        # Label encode diseases
        self.encoder = LabelEncoder()
        y_encoded = self.encoder.fit_transform(y)

        # TF-IDF vectorization with bigrams
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=2000,
            sublinear_tf=True
        )
        X_vec = self.vectorizer.fit_transform(X)

        # Train/Test split (no stratify since dataset may have 1 sample per class)
        X_train, X_test, y_train, y_test = train_test_split(
            X_vec, y_encoded, test_size=0.2, random_state=42
        )

        # Train Random Forest
        print("[INFO] Training Random Forest Classifier...")
        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=None,
            min_samples_split=2,
            random_state=42,
            n_jobs=-1
        )
        self.model.fit(X_train, y_train)

        # Evaluate
        y_pred = self.model.predict(X_test)
        acc = accuracy_score(y_test, y_pred)
        print(f"[INFO] Model Accuracy: {acc * 100:.2f}%")

        # Save model
        self.save_model()

        return {
            'accuracy': acc,
            'num_diseases': len(self.encoder.classes_),
            'num_features': X_vec.shape[1]
        }

    def save_model(self):
        """Persist trained artifacts to disk"""
        joblib.dump(self.model, MODEL_PATH)
        joblib.dump(self.vectorizer, VECTORIZER_PATH)
        joblib.dump(self.encoder, ENCODER_PATH)
        joblib.dump(self.disease_meta, META_PATH)
        print("[INFO] Model saved successfully.")

    def load_model(self) -> bool:
        """Load trained artifacts from disk"""
        try:
            self.model = joblib.load(MODEL_PATH)
            self.vectorizer = joblib.load(VECTORIZER_PATH)
            self.encoder = joblib.load(ENCODER_PATH)
            self.disease_meta = joblib.load(META_PATH)
            return True
        except FileNotFoundError:
            return False

    def is_model_trained(self) -> bool:
        return os.path.exists(MODEL_PATH)

    def predict(self, symptoms_text: str) -> list:
        """
        Returns top 3 disease predictions with metadata.
        symptoms_text: raw user input (free text or joined checkboxes)
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Train or load model first.")

        processed = self.nlp.process(symptoms_text)
        vec = self.vectorizer.transform([processed])
        proba = self.model.predict_proba(vec)[0]

        # Top 3 predictions
        top_indices = np.argsort(proba)[::-1][:3]

        results = []
        for idx in top_indices:
            disease = self.encoder.classes_[idx]
            confidence = round(proba[idx] * 100, 2)
            meta = self.disease_meta.get(disease, {})
            results.append({
                'disease': disease,
                'confidence': confidence,
                'severity': meta.get('severity', 'Unknown'),
                'specialist': meta.get('specialist', 'General Physician')
            })

        return results

    def get_recommendation(self, severity: str) -> str:
        """Returns action recommendation based on severity"""
        recommendations = {
            'Low': '✅ Monitor symptoms at home. Rest, stay hydrated, and take OTC medication if needed. Consult a doctor if symptoms worsen.',
            'Medium': '⚠️ Schedule an appointment with the recommended specialist soon. Avoid self-medication.',
            'High': '🔴 Seek medical attention promptly. Visit a clinic or hospital today.',
            'Critical': '🚨 EMERGENCY: Call emergency services (1990) or go to the nearest ER immediately!'
        }
        return recommendations.get(severity, 'Consult a medical professional.')

    def get_all_symptoms(self) -> list:
        """Return all unique individual symptoms from the dataset for checkbox UI"""
        if not self.disease_meta:
            return []
        # Reconstruct from model vocabulary
        vocab = self.vectorizer.get_feature_names_out()
        # Return single-word features only for checkbox display
        return sorted([v for v in vocab if ' ' not in v and len(v) > 3])


# Singleton
_checker = None

def get_checker() -> SymptomChecker:
    global _checker
    if _checker is None:
        _checker = SymptomChecker()
    return _checker
