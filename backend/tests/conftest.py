"""Réglages de test : ni réseau, ni clé, ni PostgreSQL. Le modèle LightGBM est le vrai."""
import os
import tempfile
from pathlib import Path

_DOSSIER = Path(tempfile.mkdtemp(prefix="f1_tests_"))
os.environ.update(
    DATABASE_URL=f"sqlite:///{_DOSSIER / 'test.db'}",
    GEMINI_API_KEY="test",
    F1_PDF_PATH=str(_DOSSIER / "absent.pdf"),
    CHROMA_DIR=str(_DOSSIER / "chroma"),
    CHUNK_SIZE="500",
    CHUNK_OVERLAP="80",
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
