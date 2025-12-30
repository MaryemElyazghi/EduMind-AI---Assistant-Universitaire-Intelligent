"""
Service NLP pour l'extraction d'entités et le preprocessing
"""
import spacy
from typing import List
from src.config import settings
from src.models.intent import Entity

class NLPService:
    """Service de traitement du langage naturel"""

    def __init__(self):
        print(f"🔧 Chargement du modèle spaCy: {settings.SPACY_MODEL}")
        try:
            self.nlp = spacy.load(settings.SPACY_MODEL)
            print(f"✅ Modèle {settings.SPACY_MODEL} chargé avec succès")
        except OSError:
            print(f"⚠️ Modèle {settings.SPACY_MODEL} non trouvé, utilisation d'un modèle vide français")
            self.nlp = spacy.blank("fr")
        
        # Entités personnalisées pour le domaine académique
        self.academic_subjects = {
            "mathématiques", "maths", "math", "algèbre", "géométrie", "calcul",
            "physique", "chimie", "biologie", "svt", "sciences",
            "français", "anglais", "espagnol", "langues",
            "histoire", "géographie", "philo", "philosophie",
            "informatique", "programmation", "code", "python", "java", "javascript",
            "économie", "gestion", "comptabilité"
        }
        
        self.document_types = {
            "cours", "exercice", "tp", "td", "devoir", "examen",
            "quiz", "test", "projet", "rapport", "mémoire",
            "livre", "article", "vidéo", "tutoriel", "pdf"
        }
    
    def extract_entities(self, text: str) -> List[Entity]:
        """Extrait les entités nommées du texte"""
        doc = self.nlp(text.lower())
        entities = []
        
        # Entités spaCy standards (personnes, lieux, organisations, etc.)
        for ent in doc.ents:
            entities.append(Entity(
                type=ent.label_,
                value=ent.text,
                confidence=0.9,  # spaCy ne fournit pas de score de confiance direct
                start=ent.start_char,
                end=ent.end_char
            ))
        
        # Détection de matières académiques
        for token in doc:
            if token.text in self.academic_subjects:
                entities.append(Entity(
                    type="MATIERE",
                    value=token.text,
                    confidence=1.0,
                    start=token.idx,
                    end=token.idx + len(token.text)
                ))
        
        # Détection de types de documents
        for token in doc:
            if token.text in self.document_types:
                entities.append(Entity(
                    type="DOCUMENT_TYPE",
                    value=token.text,
                    confidence=1.0,
                    start=token.idx,
                    end=token.idx + len(token.text)
                ))
        
        # Détection de dates (entités temporelles)
        for ent in doc.ents:
            if ent.label_ == "DATE":
                entities.append(Entity(
                    type="DATE",
                    value=ent.text,
                    confidence=0.85,
                    start=ent.start_char,
                    end=ent.end_char
                ))
        
        return entities
    
    def preprocess(self, text: str) -> str:
        """Nettoie et normalise le texte"""
        doc = self.nlp(text)
        
        # Lemmatisation et suppression des stop words
        tokens = [token.lemma_ for token in doc 
                 if not token.is_stop and not token.is_punct]
        
        return " ".join(tokens)
    
    def get_similarity(self, text1: str, text2: str) -> float:
        """Calcule la similarité sémantique entre deux textes"""
        doc1 = self.nlp(text1)
        doc2 = self.nlp(text2)
        return doc1.similarity(doc2)
    
    def tokenize(self, text: str) -> List[str]:
        """Tokenise le texte"""
        doc = self.nlp(text)
        return [token.text for token in doc]

# Instance globale
nlp_service = NLPService()