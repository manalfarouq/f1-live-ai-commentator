"""Commentaire de course, avec et sans Gemini."""
from types import SimpleNamespace

import pytest
from app.services import llm_service

TOP3 = [{"driver": "VER", "team": "Red Bull Racing", "probability": 71.0}]


def faux_gemini(monkeypatch, generer):
    models = SimpleNamespace(generate_content=generer)
    monkeypatch.setattr(llm_service, "client", SimpleNamespace(models=models))


def test_le_prompt_contient_la_course(monkeypatch):
    prompts = []

    def generer(**kw):
        prompts.append(kw["contents"])
        return SimpleNamespace(text=" Quel tour ! ")

    faux_gemini(monkeypatch, generer)
    texte = llm_service.generate_commentary(TOP3, 5, 50, 1, 71.0, ["yellow_flag"])
    assert texte == "Quel tour !"
    for attendu in ("Tour 5/50", "VER (Red Bull Racing)", "71.0% de chances de victoire", "DRAPEAU JAUNE"):
        assert attendu in prompts[0]


@pytest.mark.parametrize("top3", [TOP3, []])
def test_un_commentaire_prepare_remplace_gemini(monkeypatch, top3):
    def generer(**kw):
        raise RuntimeError("quota")

    faux_gemini(monkeypatch, generer)
    for _ in range(4):
        assert len(llm_service.generate_commentary(top3, 5, 50, 1, 71.0)) > 20
