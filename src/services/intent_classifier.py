"""
Service de classification d'intentions avec scikit-learn
"""
import json
import pickle
from pathlib import Path
from typing import List, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

from src.config import settings
from src.models.intent import IntentType, Intent

class IntentClassifier:
    """Classificateur d'intentions utilisant TF-IDF + Naive Bayes"""
    
    def __init__(self):
        self.pipeline = None
        self.model_path = settings.MODELS_DIR / "intent_classifier.pkl"
        
    def load_dataset(self, dataset_path: Path) -> Tuple[List[str], List[str]]:
        """Charge le dataset depuis JSON"""
        with open(dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        texts = []
        labels = []
        
        for intent_data in data['intents']:
            intent = intent_data['intent']
            for example in intent_data['examples']:
                texts.append(example)
                labels.append(intent)
        
        return texts, labels
    
    def train(self, dataset_path: Path = None):
        """Entraîne le modèle de classification"""
        if dataset_path is None:
            dataset_path = settings.DATA_DIR / "intents_dataset.json"
        
        print(f"📚 Chargement du dataset depuis {dataset_path}")
        texts, labels = self.load_dataset(dataset_path)
        
        print(f"✅ Dataset chargé : {len(texts)} exemples, {len(set(labels))} intentions")
        
        # Split train/test
        X_train, X_test, y_train, y_test = train_test_split(
            texts, labels, test_size=0.2, random_state=42, stratify=labels
        )
        
        # Créer le pipeline
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                ngram_range=(1, 2),  # Unigrammes et bigrammes
                max_features=1000,
                lowercase=True,
                strip_accents='unicode'
            )),
            ('clf', MultinomialNB(alpha=0.1))
        ])
        
        print("🎯 Entraînement du modèle...")
        self.pipeline.fit(X_train, y_train)
        
        # Évaluation
        y_pred = self.pipeline.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n📊 Précision sur le test set : {accuracy:.2%}")
        print("\n📈 Rapport de classification :")
        print(classification_report(y_test, y_pred, zero_division=0))
        
        # Sauvegarder le modèle
        self.save_model()
        
        return accuracy
    
    def save_model(self):
        """Sauvegarde le modèle entraîné"""
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.pipeline, f)
        print(f"💾 Modèle sauvegardé : {self.model_path}")
    
    def load_model(self):
        """Charge un modèle entraîné"""
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Modèle non trouvé : {self.model_path}. "
                "Entraînez d'abord le modèle avec train_intent_model.py"
            )
        
        with open(self.model_path, 'rb') as f:
            self.pipeline = pickle.load(f)
        print(f"✅ Modèle chargé depuis {self.model_path}")
    
    def predict(self, text: str) -> Intent:
        """Prédit l'intention d'un texte"""
        if self.pipeline is None:
            self.load_model()
        
        # Prédiction
        intent_str = self.pipeline.predict([text])[0]
        
        # Probabilités pour calculer la confiance
        probas = self.pipeline.predict_proba([text])[0]
        confidence = float(np.max(probas))
        
        # Convertir en IntentType
        try:
            intent_type = IntentType(intent_str)
        except ValueError:
            intent_type = IntentType.UNKNOWN
        
        return Intent(
            type=intent_type,
            confidence=confidence,
            raw_text=text,
            entities=[]  # Les entités seront ajoutées par le NLP service
        )
    
    def predict_batch(self, texts: List[str]) -> List[Intent]:
        """Prédit les intentions pour plusieurs textes"""
        return [self.predict(text) for text in texts]

# Instance globale
intent_classifier = IntentClassifier()