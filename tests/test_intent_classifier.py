"""
Tests unitaires pour le classificateur d'intentions
"""
import pytest
from src.services.intent_classifier import IntentClassifier
from src.models.intent import IntentType

@pytest.fixture
def classifier():
    """Fixture pour le classificateur"""
    clf = IntentClassifier()
    # Assumer que le modèle est déjà entraîné
    clf.load_model()
    return clf

def test_salutation(classifier):
    """Test de détection de salutation"""
    text = "Bonjour EduMind"
    intent = classifier.predict(text)
    assert intent.type == IntentType.SALUTATION
    assert intent.confidence > 0.5

def test_aide_devoir(classifier):
    """Test de détection d'aide aux devoirs"""
    text = "J'ai besoin d'aide pour mon exercice de physique"
    intent = classifier.predict(text)
    assert intent.type == IntentType.AIDE_DEVOIR
    assert intent.confidence > 0.5

def test_explication_concept(classifier):
    """Test de demande d'explication"""
    text = "Explique-moi comment fonctionne la photosynthèse"
    intent = classifier.predict(text)
    assert intent.type == IntentType.EXPLICATION_CONCEPT
    assert intent.confidence > 0.5

def test_recherche_ressource(classifier):
    """Test de recherche de ressources"""
    text = "Trouve-moi des tutoriels sur Python"
    intent = classifier.predict(text)
    assert intent.type == IntentType.RECHERCHE_RESSOURCE
    assert intent.confidence > 0.5

def test_planification(classifier):
    """Test de planification"""
    text = "Aide-moi à organiser mon planning de révisions"
    intent = classifier.predict(text)
    assert intent.type == IntentType.PLANIFICATION
    assert intent.confidence > 0.5

def test_batch_prediction(classifier):
    """Test de prédiction par batch"""
    texts = [
        "Bonjour",
        "J'ai un devoir difficile",
        "Qu'est-ce qu'un algorithme ?"
    ]
    intents = classifier.predict_batch(texts)
    assert len(intents) == 3
    assert all(intent.confidence > 0 for intent in intents)

def test_confidence_threshold():
    """Test du seuil de confiance"""
    from src.models.intent import Intent
    
    intent = Intent(
        type=IntentType.SALUTATION,
        confidence=0.7,
        raw_text="test"
    )
    assert intent.is_confident(threshold=0.6)
    assert not intent.is_confident(threshold=0.8)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])