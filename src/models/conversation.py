"""
Modèles pour la gestion des conversations et du contexte
"""
from typing import List, Optional, Dict
from datetime import datetime
from pydantic import BaseModel, Field
from src.models.intent import UserMessage, BotResponse

class ConversationTurn(BaseModel):
    """Un tour de conversation (message utilisateur + réponse bot)"""
    user_message: UserMessage
    bot_response: BotResponse
    timestamp: datetime = Field(default_factory=datetime.now)

class ConversationContext(BaseModel):
    """Contexte d'une conversation"""
    session_id: str
    user_id: str
    turns: List[ConversationTurn] = Field(default_factory=list)
    user_profile: Dict = Field(default_factory=dict)
    current_topic: Optional[str] = None
    entities_mentioned: List[Dict] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    def add_turn(self, user_msg: UserMessage, bot_resp: BotResponse):
        """Ajoute un tour de conversation"""
        turn = ConversationTurn(
            user_message=user_msg,
            bot_response=bot_resp
        )
        self.turns.append(turn)
        self.updated_at = datetime.now()
        
        # Mettre à jour le sujet actuel si pertinent
        if bot_resp.intent.value not in ['salutation', 'unknown']:
            self.current_topic = bot_resp.intent.value
        
        # Ajouter les entités mentionnées
        for entity in bot_resp.entities:
            self.entities_mentioned.append({
                'type': entity.type,
                'value': entity.value,
                'timestamp': datetime.now()
            })
    
    def get_recent_turns(self, n: int = 5) -> List[ConversationTurn]:
        """Récupère les n derniers tours"""
        return self.turns[-n:] if len(self.turns) >= n else self.turns
    
    def get_context_summary(self) -> str:
        """Génère un résumé du contexte pour le LLM"""
        if not self.turns:
            return "Nouvelle conversation."
        
        summary_parts = []
        
        # Sujet actuel
        if self.current_topic:
            summary_parts.append(f"Sujet actuel: {self.current_topic}")
        
        # Entités importantes mentionnées
        if self.entities_mentioned:
            recent_entities = self.entities_mentioned[-5:]
            entities_str = ", ".join([
                f"{e['type']}: {e['value']}" 
                for e in recent_entities
            ])
            summary_parts.append(f"Entités mentionnées: {entities_str}")
        
        # Derniers échanges
        recent_turns = self.get_recent_turns(3)
        if recent_turns:
            summary_parts.append("\nDerniers échanges:")
            for turn in recent_turns:
                summary_parts.append(
                    f"- Utilisateur: {turn.user_message.text}\n"
                    f"  Bot: {turn.bot_response.text[:100]}..."
                )
        
        return "\n".join(summary_parts)
    
    def clear_old_turns(self, keep_last: int = 10):
        """Garde seulement les derniers tours pour économiser la mémoire"""
        if len(self.turns) > keep_last:
            self.turns = self.turns[-keep_last:]

class UserProfile(BaseModel):
    """Profil utilisateur pour la personnalisation"""
    user_id: str
    name: Optional[str] = None
    level: Optional[str] = None  # lycée, licence, master, etc.
    subjects_of_interest: List[str] = Field(default_factory=list)
    preferred_language: str = "fr"
    learning_style: Optional[str] = None  # visuel, auditif, kinesthésique
    interaction_count: int = 0
    satisfaction_scores: List[float] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    last_active: datetime = Field(default_factory=datetime.now)
    
    def update_activity(self):
        """Met à jour la dernière activité"""
        self.last_active = datetime.now()
        self.interaction_count += 1
    
    def add_satisfaction_score(self, score: float):
        """Ajoute un score de satisfaction (0-5)"""
        if 0 <= score <= 5:
            self.satisfaction_scores.append(score)
    
    def get_average_satisfaction(self) -> float:
        """Calcule la satisfaction moyenne"""
        if not self.satisfaction_scores:
            return 0.0
        return sum(self.satisfaction_scores) / len(self.satisfaction_scores)