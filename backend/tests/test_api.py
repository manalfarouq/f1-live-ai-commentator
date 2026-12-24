"""Routes de l'API, avec le vrai modèle LightGBM et un faux Gemini."""
import json
from importlib import import_module
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.services.rag import augment
from app.services.timing import screenshot

# app.routes expose le routeur sous le même nom que son module
f1_data_router = import_module("app.routes.f1_data_router")

PILOTE = {
    "Grid": 1, "Rain": 0, "Round": 1, "Season": 2025, "DriverID": "max",
    "ConstructorName": "Red Bull", "CircuitID": "monaco",
    "lap": 50, "total_laps": 58, "current_position": 1,
}


def ligne(texte, y):
    """Une ligne telle que renvoyée par EasyOCR : (cadre, texte, confiance)."""
    return ([[0, y], [100, y], [100, y + 20], [0, y + 20]], texte, 0.9)


CLASSEMENT = [
    ligne("LAP 23 / 58", 0),
    ligne("1 VERSTAPPEN", 40),
    ligne("2 NORRIS", 80),
    ligne("3 LECLERC", 120),
]


@pytest.fixture
def capture(monkeypatch):
    """Remplace EasyOCR et YOLO, trop lourds pour les tests."""
    monkeypatch.setattr(screenshot, "extract_text_from_image", lambda chemin: CLASSEMENT)
    monkeypatch.setattr(screenshot, "detect_row_indicators", lambda chemin: {2: "fastest_lap"})
    return {"file": ("../../capture.png", b"image", "image/png")}


@pytest.fixture
def gemini(monkeypatch):
    """Faux client Gemini et faux extraits du règlement."""
    morceaux = [SimpleNamespace(text="Danger "), SimpleNamespace(text="en piste.")]
    models = SimpleNamespace(
        generate_content=lambda **kw: SimpleNamespace(text="Danger en piste."),
        generate_content_stream=lambda **kw: iter(morceaux),
    )
    monkeypatch.setattr(augment, "client", SimpleNamespace(models=models))
    monkeypatch.setattr(augment, "retriever", lambda question: ["extrait du règlement"])


def test_le_leader_est_predit_devant_le_dernier(client):
    leader = client.post("/predict", json=PILOTE).json()
    dernier = client.post(
        "/predict", json={**PILOTE, "Grid": 20, "current_position": 20}
    ).json()
    assert 1 <= leader["position_predite"] < dernier["position_predite"] <= 20


def test_le_reglement_est_indexe_au_demarrage(monkeypatch):
    main = import_module("app.main")
    appels = []
    monkeypatch.setattr(main, "indexer", lambda: appels.append("indexé"))
    with TestClient(main.app):
        assert appels == ["indexé"]


def test_model_info(client):
    info = client.get("/model-info").json()
    assert info["model_loaded"] is True
    assert info["nb_features"] == 43


def test_extraction_enregistree_en_base(client, capture):
    data = client.post("/f1-data/extract?save_to_db=true", files=capture).json()
    assert [d["driver"] for d in data["drivers"]] == ["VER", "NOR", "LEC"]
    assert data["drivers"][1]["indicator"] == "fastest_lap"
    assert data["lap_info"]["current_lap"] == 23

    course = client.get(f"/f1-data/races/{data['race_id']}").json()
    assert [p["driver"] for p in course["positions"]] == ["VER", "NOR", "LEC"]


def test_image_vers_prediction_et_commentaire(client, capture, monkeypatch):
    monkeypatch.setattr(f1_data_router, "generate_commentary", lambda top3: "Quel départ !")
    data = client.post("/f1-data/analyser-et-predire", files=capture).json()
    assert data["active_drivers"] == 3
    assert data["commentary"] == "Quel départ !"


def test_chat(client, gemini):
    reponse = client.post("/rag/chat", json={"question": "Drapeau jaune ?"})
    assert reponse.json() == {"question": "Drapeau jaune ?", "answer": "Danger en piste."}


def test_chat_en_flux(client, gemini):
    reponse = client.post("/rag/chat/stream", json={"question": "Drapeau jaune ?"})
    lignes = [ligne[6:] for ligne in reponse.text.split("\n\n") if ligne]
    assert lignes.pop() == "[DONE]"
    assert "".join(json.loads(x)["delta"]["text"] for x in lignes) == "Danger en piste."


def test_le_chat_repond_meme_sans_le_reglement(client, gemini, monkeypatch):
    def indisponible(question):
        raise RuntimeError("modèle d'embeddings introuvable")

    monkeypatch.setattr(augment, "retriever", indisponible)
    reponse = client.post("/rag/chat", json={"question": "Drapeau jaune ?"})
    assert reponse.json()["answer"] == "Danger en piste."
