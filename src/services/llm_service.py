"""
Service de génération de réponses avec LLM (Ollama ou OpenAI)
"""
from typing import Optional
import requests
from src.config import settings
from src.models.intent import IntentType

class LLMService:
    """Service pour générer des réponses avec un LLM"""
    
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        
        if self.provider == "ollama":
            self.base_url = settings.OLLAMA_BASE_URL
            self.model = settings.OLLAMA_MODEL
        elif self.provider == "openai":
            from openai import OpenAI
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
            self.model = "gpt-3.5-turbo"
        else:
            raise ValueError(f"Provider non supporté: {self.provider}")
    
    def generate_response(
        self,
        user_message: str,
        intent: IntentType,
        context_summary: str = "",
        entities: list = None
    ) -> str:
        """Génère une réponse contextuelle"""
        
        # Construire le prompt selon l'intention
        system_prompt = self._get_system_prompt(intent)
        user_prompt = self._build_user_prompt(
            user_message, context_summary, entities
        )
        
        if self.provider == "ollama":
            return self._generate_ollama(system_prompt, user_prompt)
        elif self.provider == "openai":
            return self._generate_openai(system_prompt, user_prompt)
    
    def _get_system_prompt(self, intent: IntentType) -> str:
        """Génère le prompt système selon l'intention"""
        base_prompt = """Tu es EduMind AI, un assistant éducatif intelligent et bienveillant.
Tu aides les étudiants avec leurs études de manière pédagogique et encourageante.

Règles importantes:
- Sois concis mais complet
- Utilise des exemples concrets
- Encourage l'apprentissage actif
- Adapte ton niveau de langage à l'étudiant
- Cite tes sources quand pertinent
"""
        
        intent_prompts = {
            IntentType.SALUTATION: base_prompt + "\nAccueille chaleureusement l'étudiant.",
            
            IntentType.AIDE_DEVOIR: base_prompt + """
Pour les devoirs:
- Ne donne JAMAIS la réponse directe
- Guide l'étudiant avec des questions
- Donne des indices progressifs
- Explique la méthodologie""",
            
            IntentType.EXPLICATION_CONCEPT: base_prompt + """
Pour les explications:
- Commence par une définition simple
- Donne des analogies ou exemples concrets
- Structure en points clairs
- Termine par une application pratique""",
            
            IntentType.RECHERCHE_RESSOURCE: base_prompt + """
Pour les ressources:
- Recommande des sources fiables et variées
- Explique pourquoi chaque ressource est pertinente
- Adapte au niveau de l'étudiant""",
            
            IntentType.PLANIFICATION: base_prompt + """
Pour la planification:
- Propose un plan structuré et réaliste
- Considère les deadlines
- Équilibre travail et repos
- Donne des conseils d'organisation""",
            
            IntentType.EVALUATION: base_prompt + """
Pour l'évaluation:
- Pose des questions progressives
- Donne du feedback constructif
- Identifie les points à améliorer
- Encourage les progrès"""
        }
        
        return intent_prompts.get(intent, base_prompt)
    
    def _build_user_prompt(
        self, 
        message: str, 
        context: str,
        entities: Optional[list]
    ) -> str:
        """Construit le prompt utilisateur avec contexte"""
        prompt_parts = []
        
        if context and context != "Nouvelle conversation.":
            prompt_parts.append(f"CONTEXTE DE LA CONVERSATION:\n{context}\n")
        
        if entities:
            entities_str = ", ".join([
                f"{e.type}: {e.value}" for e in entities
            ])
            prompt_parts.append(f"ENTITÉS DÉTECTÉES: {entities_str}\n")
        
        prompt_parts.append(f"QUESTION DE L'ÉTUDIANT:\n{message}")
        
        return "\n".join(prompt_parts)
    
    def _generate_ollama(self, system_prompt: str, user_prompt: str) -> str:
        """Génère avec Ollama"""
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": f"{system_prompt}\n\n{user_prompt}",
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                    }
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json()["response"]
        except Exception as e:
            print(f"❌ Erreur Ollama: {e}")
            return self._fallback_response()
    
    def _generate_openai(self, system_prompt: str, user_prompt: str) -> str:
        """Génère avec OpenAI"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"❌ Erreur OpenAI: {e}")
            return self._fallback_response()
    
    def _fallback_response(self) -> str:
        """Réponse de secours si le LLM échoue"""
        return """Je suis désolé, je rencontre actuellement des difficultés techniques. 
Pouvez-vous reformuler votre question ou réessayer dans un instant ?"""

# Instance globale
llm_service = LLMService()