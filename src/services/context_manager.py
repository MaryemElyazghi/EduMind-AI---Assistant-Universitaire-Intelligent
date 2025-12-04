"""
Service de gestion du contexte conversationnel
"""
import uuid
from typing import Dict, Optional
from datetime import datetime, timedelta
from src.models.conversation import ConversationContext, UserProfile
from src.models.intent import UserMessage, BotResponse

class ContextManager:
    """Gestionnaire de contexte pour les conversations"""
    
    def __init__(self):
        # Stockage en mémoire (à remplacer par Redis/DB en production)
        self.active_contexts: Dict[str, ConversationContext] = {}
        self.user_profiles: Dict[str, UserProfile] = {}
        self.context_timeout = timedelta(hours=2)  # Timeout de session
    
    def create_session(self, user_id: str) -> str:
        """Crée une nouvelle session de conversation"""
        session_id = str(uuid.uuid4())
        
        # Charger ou créer le profil utilisateur
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = UserProfile(user_id=user_id)
        
        # Créer le contexte
        context = ConversationContext(
            session_id=session_id,
            user_id=user_id,
            user_profile=self.user_profiles[user_id].dict()
        )
        
        self.active_contexts[session_id] = context
        return session_id
    
    def get_context(self, session_id: str) -> Optional[ConversationContext]:
        """Récupère le contexte d'une session"""
        context = self.active_contexts.get(session_id)
        
        if context:
            # Vérifier le timeout
            time_since_update = datetime.now() - context.updated_at
            if time_since_update > self.context_timeout:
                # Session expirée
                self.close_session(session_id)
                return None
        
        return context
    
    def update_context(
        self, 
        session_id: str,
        user_msg: UserMessage,
        bot_resp: BotResponse
    ):
        """Met à jour le contexte avec un nouveau tour"""
        context = self.get_context(session_id)
        if not context:
            raise ValueError(f"Session {session_id} introuvable ou expirée")
        
        context.add_turn(user_msg, bot_resp)
        
        # Nettoyer les anciens tours si nécessaire
        context.clear_old_turns(keep_last=10)
        
        # Mettre à jour le profil utilisateur
        user_profile = self.user_profiles.get(context.user_id)
        if user_profile:
            user_profile.update_activity()
    
    def get_context_summary(self, session_id: str) -> str:
        """Obtient un résumé du contexte pour le LLM"""
        context = self.get_context(session_id)
        if not context:
            return "Nouvelle conversation."
        return context.get_context_summary()
    
    def close_session(self, session_id: str):
        """Ferme une session"""
        if session_id in self.active_contexts:
            del self.active_contexts[session_id]
    
    def get_user_profile(self, user_id: str) -> Optional[UserProfile]:
        """Récupère le profil d'un utilisateur"""
        return self.user_profiles.get(user_id)
    
    def update_user_profile(self, user_id: str, **kwargs):
        """Met à jour le profil utilisateur"""
        profile = self.user_profiles.get(user_id)
        if not profile:
            profile = UserProfile(user_id=user_id)
            self.user_profiles[user_id] = profile
        
        for key, value in kwargs.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
    
    def add_user_interest(self, user_id: str, subject: str):
        """Ajoute un sujet d'intérêt à l'utilisateur"""
        profile = self.get_user_profile(user_id)
        if profile and subject not in profile.subjects_of_interest:
            profile.subjects_of_interest.append(subject)
    
    def get_active_sessions_count(self) -> int:
        """Retourne le nombre de sessions actives"""
        return len(self.active_contexts)
    
    def cleanup_expired_sessions(self):
        """Nettoie les sessions expirées"""
        expired = []
        now = datetime.now()
        
        for session_id, context in self.active_contexts.items():
            if now - context.updated_at > self.context_timeout:
                expired.append(session_id)
        
        for session_id in expired:
            self.close_session(session_id)
        
        return len(expired)

# Instance globale
context_manager = ContextManager()