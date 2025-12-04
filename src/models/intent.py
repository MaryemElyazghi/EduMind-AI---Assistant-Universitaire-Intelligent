"""
Modèles de données pour les intentions et entités
"""
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class IntentType(str, Enum):
    """Types d'intentions supportées"""
    SALUTATION = "salutation"
    AIDE_DEVOIR = "aide_devoir"
    EXPLICATION_CONCEPT = "explication_concept"
    RECHERCHE_RESSOURCE = "recherche_ressource"
    PLANIFICATION = "planification"
    INFO_ADMINISTRATIVE = "info_administrative"
    EVALUATION = "evaluation"
    UNKNOWN = "unknown"

class Entity(BaseModel):
    """Entité extraite du message"""
    type: str  # matière, date, document_type, etc.
    value: str
    confidence: float = Field(ge=0.0, le=1.0)
    start: Optional[int] = None
    end: Optional[int] = None

class Intent(BaseModel):
    """Intention détectée"""
    type: IntentType
    confidence: float = Field(ge=0.0, le=1.0)
    entities: List[Entity] = Field(default_factory=list)
    raw_text: str
    
    def is_confident(self, threshold: float = 0.6) -> bool:
        """Vérifie si la confiance est suffisante"""
        return self.confidence >= threshold

class UserMessage(BaseModel):
    """Message utilisateur"""
    text: str
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    session_id: Optional[str] = None

class BotResponse(BaseModel):
    """Réponse du bot"""
    text: str
    intent: IntentType
    confidence: float
    entities: List[Entity] = Field(default_factory=list)
    agent: Optional[str] = None  # Quel agent a répondu
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Dict = Field(default_factory=dict)

class TrainingExample(BaseModel):
    """Exemple d'entraînement pour la classification"""
    text: str
    intent: IntentType
    entities: List[Dict] = Field(default_factory=list)