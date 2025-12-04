"""
Script pour entraîner le modèle de classification d'intentions
"""
from src.services.intent_classifier import intent_classifier
from src.config import settings

def main():
    """Entraîne et sauvegarde le modèle"""
    print("=" * 60)
    print("🎓 EduMind AI - Entraînement du Classificateur d'Intentions")
    print("=" * 60)
    
    dataset_path = settings.DATA_DIR / "intents_dataset.json"
    
    if not dataset_path.exists():
        print(f"❌ Dataset non trouvé : {dataset_path}")
        print("Créez d'abord le fichier data/intents_dataset.json")
        return
    
    # Entraîner le modèle
    accuracy = intent_classifier.train(dataset_path)
    
    print("\n" + "=" * 60)
    print(f"✅ Entraînement terminé avec succès!")
    print(f"📊 Précision finale : {accuracy:.2%}")
    print("=" * 60)
    
    # Test rapide
    print("\n🧪 Test rapide du modèle :\n")
    test_phrases = [
        "Bonjour EduMind !",
        "J'ai besoin d'aide pour mon devoir de maths",
        "Explique-moi la théorie de la relativité",
        "Trouve-moi des cours sur Python",
        "Aide-moi à planifier mes révisions"
    ]
    
    for phrase in test_phrases:
        intent = intent_classifier.predict(phrase)
        print(f"📝 '{phrase}'")
        print(f"   → Intention: {intent.type.value} (confiance: {intent.confidence:.2%})")
        print()

if __name__ == "__main__":
    main()