"""
Chatbot principal EduMind AI
Orchestre tous les services (NLP, Intent, Context, LLM)
"""
from datetime import datetime
from src.models.intent import UserMessage, BotResponse, IntentType
from src.services.intent_classifier import intent_classifier
from src.services.nlp_service import nlp_service
from src.services.context_manager import context_manager
from src.services.llm_service import llm_service
from src.config import settings

class EduMindChatbot:
    """Chatbot principal orchestrant tous les composants"""
    
    def __init__(self):
        print("🤖 Initialisation d'EduMind AI...")
        
        # Charger le modèle d'intentions
        try:
            intent_classifier.load_model()
            print("✅ Modèle d'intentions chargé")
        except FileNotFoundError:
            print("⚠️  Modèle non trouvé. Entraînez d'abord avec: python train_intent_model.py")
            raise
        
        print("✅ EduMind AI prêt!")
    
    def start_conversation(self, user_id: str) -> str:
        """Démarre une nouvelle conversation"""
        session_id = context_manager.create_session(user_id)
        return session_id
    
    def process_message(
        self,
        text: str,
        user_id: str,
        session_id: str = None
    ) -> BotResponse:
        """
        Traite un message utilisateur et génère une réponse
        
        Pipeline:
        1. Classification d'intention
        2. Extraction d'entités (NER)
        3. Récupération du contexte
        4. Génération de réponse avec LLM
        5. Mise à jour du contexte
        """
        
        # Créer une session si nécessaire
        if not session_id:
            session_id = self.start_conversation(user_id)
        
        # 1. Créer le message utilisateur
        user_message = UserMessage(
            text=text,
            user_id=user_id,
            session_id=session_id,
            timestamp=datetime.now()
        )
        
        # 2. Classification d'intention
        intent = intent_classifier.predict(text)
        print(f"🎯 Intention détectée: {intent.type.value} ({intent.confidence:.2%})")
        
        # 3. Extraction d'entités
        entities = nlp_service.extract_entities(text)
        intent.entities = entities
        
        if entities:
            print(f"📋 Entités: {[(e.type, e.value) for e in entities]}")
        
        # 4. Récupération du contexte
        context_summary = context_manager.get_context_summary(session_id)
        
        # 5. Génération de réponse
        if intent.type == IntentType.SALUTATION:
            # Réponse simple pour les salutations
            response_text = self._handle_salutation(user_id)
        elif not intent.is_confident(settings.INTENT_CONFIDENCE_THRESHOLD):
            # Confiance trop faible
            response_text = self._handle_unclear_intent(text)
        else:
            # Génération avec LLM
            response_text = llm_service.generate_response(
                user_message=text,
                intent=intent.type,
                context_summary=context_summary,
                entities=entities
            )
        
        # 6. Créer la réponse
        bot_response = BotResponse(
            text=response_text,
            intent=intent.type,
            confidence=intent.confidence,
            entities=entities,
            agent="main_chatbot",
            timestamp=datetime.now(),
            metadata={"session_id": session_id}
        )
        
        # 7. Mettre à jour le contexte
        context_manager.update_context(session_id, user_message, bot_response)
        
        # 8. Mettre à jour les intérêts de l'utilisateur
        self._update_user_interests(user_id, entities)
        
        return bot_response
    
    def _handle_salutation(self, user_id: str) -> str:
        """Gère les salutations"""
        profile = context_manager.get_user_profile(user_id)
        
        if profile and profile.name:
            return f"Bonjour {profile.name} ! 👋 Comment puis-je t'aider aujourd'hui ?"
        
        return "Bonjour ! 👋 Je suis EduMind AI, ton assistant d'apprentissage. Comment puis-je t'aider aujourd'hui ?"
    
    def _handle_unclear_intent(self, text: str) -> str:
        """Gère les intentions peu claires"""
        return f"""Je ne suis pas certain de comprendre ta demande. 
        
Voici ce que je peux faire pour toi :
- 📚 T'aider avec tes devoirs (sans donner les réponses directement !)
- 💡 Expliquer des concepts complexes
- 🔍 Trouver des ressources d'apprentissage
- 📅 T'aider à planifier tes révisions
- ✅ Évaluer tes connaissances avec des quiz

Peux-tu reformuler ta question ?"""
    
    def _update_user_interests(self, user_id: str, entities: list):
        """Met à jour les centres d'intérêt de l'utilisateur"""
        for entity in entities:
            if entity.type == "MATIERE":
                context_manager.add_user_interest(user_id, entity.value)
    
    def get_user_stats(self, user_id: str) -> dict:
        """Obtient les statistiques d'un utilisateur"""
        profile = context_manager.get_user_profile(user_id)
        if not profile:
            return {}
        
        return {
            "interaction_count": profile.interaction_count,
            "subjects_of_interest": profile.subjects_of_interest,
            "average_satisfaction": profile.get_average_satisfaction(),
            "member_since": profile.created_at.strftime("%Y-%m-%d"),
            "last_active": profile.last_active.strftime("%Y-%m-%d %H:%M")
        }
    
    def add_feedback(self, user_id: str, score: float):
        """Enregistre un feedback utilisateur"""
        profile = context_manager.get_user_profile(user_id)
        if profile:
            profile.add_satisfaction_score(score)

# Instance globale
chatbot = EduMindChatbot()