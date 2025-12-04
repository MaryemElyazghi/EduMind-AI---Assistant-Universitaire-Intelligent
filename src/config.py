"""
Configuration centralisée pour EduMind AI
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_load_dotenv

# Charger les variables d'environnement
load_dotenv()

class Settings(BaseSettings):
    """Configuration de l'application"""
    
    # Application
    PROJECT_NAME: str = "EduMind AI"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = os.getenv("DEBUG", "True") == "True"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Chemins
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    MODELS_DIR: Path = BASE_DIR / "models"
    
    # LLM Configuration
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "ollama")
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # NLP Configuration
    SPACY_MODEL: str = "fr_core_news_md"
    MAX_CONTEXT_LENGTH: int = 5
    INTENT_CONFIDENCE_THRESHOLD: float = 0.6
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./edumind.db")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Instance globale
settings = Settings()

# Créer les dossiers nécessaires
settings.DATA_DIR.mkdir(exist_ok=True)
settings.MODELS_DIR.mkdir(exist_ok=True)