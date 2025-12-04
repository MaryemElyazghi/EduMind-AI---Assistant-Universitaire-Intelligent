# 🎓 EduMind AI - Assistant Universitaire Intelligent

Assistant IA conversationnel pour accompagner les étudiants dans leur parcours académique.

## 📋 Fonctionnalités (Sprints 1 & 2)

### ✅ Sprint 1 : Fondations
- [x] Classification d'intentions (7 intentions principales)
- [x] Architecture modulaire et extensible
- [x] Dataset d'entraînement avec 100+ exemples
- [x] Tests unitaires
- [x] Modèle TF-IDF + Naive Bayes (85%+ précision)

### ✅ Sprint 2 : NLP Avancé & Contexte
- [x] Extraction d'entités nommées (NER)
- [x] Gestion de contexte conversationnel
- [x] Mémoire à court terme (5-10 tours)
- [x] Profils utilisateurs persistants
- [x] Génération de réponses avec LLM (Ollama/OpenAI)
- [x] Interface Streamlit interactive

## 🛠️ Stack Technologique

- **Backend:** Python 3.11, FastAPI
- **NLP:** spaCy, scikit-learn, Transformers
- **LLM:** Ollama (Llama 3) / OpenAI GPT-3.5
- **Frontend:** Streamlit
- **Database:** SQLite (évolutif vers PostgreSQL)
- **Gestion dépendances:** Poetry

## 📦 Installation

### 1. Prérequis
```bash
python --version  # 3.11+
git --version
```

### 2. Cloner le projet
```bash
git clone <votre-repo>
cd edumind-ai
```

### 3. Installer Poetry
```bash
# macOS/Linux
curl -sSL https://install.python-poetry.org | python3 -

# Windows
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -
```

### 4. Installer les dépendances
```bash
poetry install
poetry shell
```

### 5. Télécharger les modèles spaCy
```bash
python -m spacy download fr_core_news_md
```

### 6. Installer Ollama (Optionnel)
```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.com/install.sh | sh

# Démarrer Ollama
ollama serve

# Télécharger Llama 3 (dans un autre terminal)
ollama pull llama3
```

### 7. Configuration
Créez un fichier `.env` :
```env
PROJECT_NAME=EduMind AI
ENVIRONMENT=development

# LLM Configuration
LLM_PROVIDER=ollama  # ou 'openai'
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3

# OpenAI (si vous utilisez OpenAI)
OPENAI_API_KEY=your_key_here

# Database
DATABASE_URL=sqlite:///./edumind.db

DEBUG=True
LOG_LEVEL=INFO
```

## 🚀 Utilisation

### 1. Entraîner le modèle d'intentions
```bash
python train_intent_model.py
```

Sortie attendue :
```
📚 Chargement du dataset depuis data/intents_dataset.json
✅ Dataset chargé : 100+ exemples, 8 intentions
🎯 Entraînement du modèle...
📊 Précision sur le test set : 87%
💾 Modèle sauvegardé
```

### 2. Lancer l'application Streamlit
```bash
streamlit run app.py
```

L'application s'ouvrira sur `http://localhost:8501`

### 3. Tester le chatbot
```python
# Test interactif
from src.chatbot import chatbot

# Démarrer une conversation
user_id = "test_user"
session_id = chatbot.start_conversation(user_id)

# Envoyer un message
response = chatbot.process_message(
    text="Bonjour ! J'ai besoin d'aide en mathématiques",
    user_id=user_id,
    session_id=session_id
)

print(response.text)
```

### 4. Lancer les tests
```bash
pytest tests/ -v
```

## 📂 Structure du Projet

```
edumind-ai/
├── src/
│   ├── config.py                 # Configuration centralisée
│   ├── chatbot.py                # Chatbot principal
│   ├── models/
│   │   ├── intent.py             # Modèles d'intentions
│   │   └── conversation.py       # Modèles de conversation
│   ├── services/
│   │   ├── intent_classifier.py  # Classification d'intentions
│   │   ├── nlp_service.py        # Service NLP (spaCy)
│   │   ├── context_manager.py    # Gestion du contexte
│   │   └── llm_service.py        # Génération avec LLM
│   └── api/
│       └── routes.py             # API REST (Sprint 3)
├── data/
│   └── intents_dataset.json      # Dataset d'entraînement
├── models/
│   └── intent_classifier.pkl     # Modèle entraîné
├── tests/
│   └── test_intent_classifier.py # Tests unitaires
├── app.py                        # Application Streamlit
├── train_intent_model.py         # Script d'entraînement
├── .env                          # Variables d'environnement
├── pyproject.toml                # Configuration Poetry
└── README.md                     # Ce fichier
```

## 🎯 Intentions Supportées

| Intention | Description | Exemples |
|-----------|-------------|----------|
| `salutation` | Salutations | "Bonjour", "Salut EduMind" |
| `aide_devoir` | Aide aux devoirs | "J'ai un devoir en maths" |
| `explication_concept` | Explications | "C'est quoi la photosynthèse ?" |
| `recherche_ressource` | Recherche de ressources | "Trouve-moi des cours sur Python" |
| `planification` | Planification d'études | "Aide-moi à organiser mes révisions" |
| `info_administrative` | Infos administratives | "Quelles sont les dates d'examen ?" |
| `evaluation` | Tests et quiz | "Teste mes connaissances" |
| `unknown` | Intention inconnue | Messages non compris |

## 🧪 Tests

### Tests d'intégration rapides
```bash
# Test du classificateur
python -c "from src.services.intent_classifier import intent_classifier; \
intent_classifier.load_model(); \
print(intent_classifier.predict('Bonjour'))"

# Test du service NLP
python -c "from src.services.nlp_service import nlp_service; \
print(nlp_service.extract_entities('J ai un devoir de physique'))"
```

### Tests unitaires complets
```bash
pytest tests/ -v --cov=src --cov-report=html
```

## 📊 Métriques de Performance

### Sprint 1
- **Précision classification:** 87%
- **F1-Score moyen:** 0.85
- **Temps de prédiction:** < 50ms

### Sprint 2
- **Extraction d'entités:** 80%+ précision
- **Génération LLM:** 2-5s (Ollama local)
- **Gestion contexte:** 10 tours maximum

## 🔧 Dépannage

### Erreur "Modèle non trouvé"
```bash
python train_intent_model.py
```

### Ollama ne répond pas
```bash
# Vérifier si Ollama tourne
curl http://localhost:11434/api/tags

# Redémarrer Ollama
ollama serve
```

### Erreur spaCy
```bash
python -m spacy download fr_core_news_md
```

### Problème de dépendances
```bash
poetry lock --no-update
poetry install
```

## 🚧 Prochaines Étapes (Sprint 3)

- [ ] RAG (Retrieval Augmented Generation)
- [ ] Base de données vectorielle (Chroma)
- [ ] Recherche sémantique sur documents
- [ ] API REST avec FastAPI
- [ ] Déploiement Docker

## 📚 Ressources

- [Documentation spaCy](https://spacy.io/)
- [LangChain](https://python.langchain.com/)
- [Ollama](https://ollama.com/)
- [Streamlit](https://streamlit.io/)

## 🤝 Contribution

1. Fork le projet
2. Créer une branche (`git checkout -b feature/amazing`)
3. Commit (`git commit -m 'Add amazing feature'`)
4. Push (`git push origin feature/amazing`)
5. Ouvrir une Pull Request

## 📝 Licence

MIT License

## 👥 Auteurs

Equipe EduMind AI

