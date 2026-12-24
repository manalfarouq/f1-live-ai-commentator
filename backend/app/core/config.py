# backend/app/core/config.py
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_PARENTS = Path(__file__).resolve().parents

# Racine du projet = le dossier qui contient "models/".
# Docker : /app (parents[2]) ; en local : la racine du dépôt (parents[3]).
ROOT_DIR = next(
    (p for p in (_PARENTS[2], _PARENTS[3]) if (p / "models").is_dir()),
    _PARENTS[2],
)
MODEL_DIR = ROOT_DIR / "models"


class Settings(BaseSettings):
    DATABASE_URL: str
    GEMINI_API_KEY: str
    HF_TOKEN: str = ""

    F1_PDF_PATH: str = str(ROOT_DIR / "data/rag/f1_regles.pdf")
    CHROMA_DIR: str = str(ROOT_DIR / "data/rag/chroma_db")
    COLLECTION_NAME: str = "f1_knowledge"
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 80
    EMBED_MODEL: str = "all-MiniLM-L6-v2"

    # Origines autorisées à appeler l'API, séparées par des virgules
    CORS_ORIGINS: str = "http://localhost:3000"
    MAX_IMAGE_MB: int = 10
    MAX_VIDEO_MB: int = 500

    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"), case_sensitive=True, extra="ignore"
    )


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
