"""
Interface Streamlit pour EduMind AI
"""
import streamlit as st
from datetime import datetime
from src.chatbot import chatbot
from src.config import settings

# Configuration de la page
st.set_page_config(
    page_title="EduMind AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    .main-title {
        text-align: center;
        color: #4A90E2;
        font-size: 3rem;
        margin-bottom: 0;
    }
    .subtitle {
        text-align: center;
        color: #7B8A8B;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #E8F4F8;
        border-left: 4px solid #4A90E2;
    }
    .bot-message {
        background-color: #F0F0F0;
        border-left: 4px solid #50C878;
    }
    .confidence-high { color: #50C878; font-weight: bold; }
    .confidence-medium { color: #FFA500; font-weight: bold; }
    .confidence-low { color: #FF6B6B; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# Initialisation de la session
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "user_id" not in st.session_state:
    st.session_state.user_id = f"user_{datetime.now().timestamp()}"

# Fonction pour démarrer une session
def start_session():
    if st.session_state.session_id is None:
        st.session_state.session_id = chatbot.start_conversation(
            st.session_state.user_id
        )

# Header
st.markdown('<h1 class="main-title">🎓 EduMind AI</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Ton assistant d\'apprentissage intelligent</p>',
    unsafe_allow_html=True
)

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Info utilisateur
    st.subheader("👤 Profil")
    user_name = st.text_input("Ton prénom", key="user_name")
    
    if user_name and st.button("Enregistrer le prénom"):
        from src.services.context_manager import context_manager
        context_manager.update_user_profile(
            st.session_state.user_id,
            name=user_name
        )
        st.success(f"Bienvenue, {user_name} ! 👋")
    
    st.divider()
    
    # Statistiques
    st.subheader("📊 Statistiques")
    try:
        stats = chatbot.get_user_stats(st.session_state.user_id)
        if stats:
            st.metric("Messages envoyés", stats.get("interaction_count", 0))
            
            if stats.get("subjects_of_interest"):
                st.write("**Sujets d'intérêt:**")
                for subject in stats["subjects_of_interest"]:
                    st.write(f"- {subject}")
            
            if stats.get("average_satisfaction", 0) > 0:
                st.metric(
                    "Satisfaction moyenne",
                    f"{stats['average_satisfaction']:.1f}/5"
                )
    except:
        pass
    
    st.divider()
    
    # Actions
    st.subheader("🛠️ Actions")
    if st.button("🔄 Nouvelle conversation"):
        st.session_state.messages = []
        st.session_state.session_id = None
        st.rerun()
    
    if st.button("ℹ️ À propos"):
        st.info(f"""
        **EduMind AI v{settings.VERSION}**
        
        Assistant éducatif intelligent utilisant:
        - NLP avancé (spaCy)
        - Classification d'intentions
        - LLM ({settings.LLM_PROVIDER})
        - Gestion de contexte
        
        Environnement: {settings.ENVIRONMENT}
        """)

# Zone de chat principale
chat_container = st.container()

# Afficher l'historique
with chat_container:
    for message in st.session_state.messages:
        role = message["role"]
        content = message["content"]
        
        if role == "user":
            st.markdown(
                f'<div class="chat-message user-message">👤 <b>Toi:</b><br>{content}</div>',
                unsafe_allow_html=True
            )
        else:
            intent = message.get("intent", "")
            confidence = message.get("confidence", 0)
            entities = message.get("entities", [])
            
            # Couleur selon la confiance
            if confidence > 0.8:
                conf_class = "confidence-high"
            elif confidence > 0.6:
                conf_class = "confidence-medium"
            else:
                conf_class = "confidence-low"
            
            metadata = f'<small>Intention: <span class="{conf_class}">{intent}</span> ({confidence:.0%})'
            if entities:
                entities_str = ", ".join([f"{e['type']}: {e['value']}" for e in entities])
                metadata += f' | Entités: {entities_str}'
            metadata += '</small>'
            
            st.markdown(
                f'<div class="chat-message bot-message">🤖 <b>EduMind:</b><br>{content}<br>{metadata}</div>',
                unsafe_allow_html=True
            )

# Zone de saisie
st.divider()
col1, col2 = st.columns([6, 1])

with col1:
    user_input = st.text_input(
        "Message",
        placeholder="Pose ta question ici...",
        label_visibility="collapsed",
        key="user_input"
    )

with col2:
    send_button = st.button("Envoyer ✉️", use_container_width=True)

# Traitement du message
if send_button and user_input:
    # Démarrer la session si nécessaire
    start_session()
    
    # Ajouter le message utilisateur
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })
    
    # Traiter avec le chatbot
    with st.spinner("🤔 EduMind réfléchit..."):
        try:
            response = chatbot.process_message(
                text=user_input,
                user_id=st.session_state.user_id,
                session_id=st.session_state.session_id
            )
            
            # Ajouter la réponse
            st.session_state.messages.append({
                "role": "assistant",
                "content": response.text,
                "intent": response.intent.value,
                "confidence": response.confidence,
                "entities": [
                    {"type": e.type, "value": e.value} 
                    for e in response.entities
                ]
            })
            
        except Exception as e:
            st.error(f"❌ Erreur: {str(e)}")
    
    st.rerun()

# Zone de feedback
if len(st.session_state.messages) > 0:
    st.divider()
    col1, col2, col3, col4, col5 = st.columns(5)
    
    st.write("**Cette réponse t'a aidé ?**")
    
    if col1.button("⭐"):
        chatbot.add_feedback(st.session_state.user_id, 1)
        st.success("Merci pour ton feedback !")
    if col2.button("⭐⭐"):
        chatbot.add_feedback(st.session_state.user_id, 2)
        st.success("Merci pour ton feedback !")
    if col3.button("⭐⭐⭐"):
        chatbot.add_feedback(st.session_state.user_id, 3)
        st.success("Merci pour ton feedback !")
    if col4.button("⭐⭐⭐⭐"):
        chatbot.add_feedback(st.session_state.user_id, 4)
        st.success("Merci pour ton feedback !")
    if col5.button("⭐⭐⭐⭐⭐"):
        chatbot.add_feedback(st.session_state.user_id, 5)
        st.success("Merci pour ton feedback !")

# Footer
st.divider()
st.markdown(
    '<p style="text-align: center; color: #7B8A8B;">Made with ❤️ by EduMind Team</p>',
    unsafe_allow_html=True
)