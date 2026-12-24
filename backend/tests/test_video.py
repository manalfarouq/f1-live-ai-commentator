"""Analyse vidéo : deux analyses simultanées ne se mélangent pas."""
import threading
from importlib import import_module
from pathlib import Path

import cv2
import numpy as np
import pytest
from app.services import video_service
from app.services.video_service import RythmeCommentaires

# app.routes expose le routeur sous le même nom que son module
video_router = import_module("app.routes.video_router")


def creer_video(chemin: Path, gris: int, secondes: int = 6) -> bytes:
    video = cv2.VideoWriter(str(chemin), cv2.VideoWriter_fourcc(*"MJPG"), 5, (64, 64))
    for _ in range(5 * secondes):
        video.write(np.full((64, 64, 3), gris, dtype=np.uint8))
    video.release()
    return chemin.read_bytes()


@pytest.fixture
def analyse(monkeypatch):
    """Faux OCR : le « pilote » est la teinte de l'image réellement lue."""
    dossiers = set()
    attente = threading.Barrier(2, timeout=10)

    def fausse_vision(chemin):
        dossiers.add(Path(chemin).parent)
        attente.wait()  # force les deux analyses à avancer en même temps
        teinte = "SOMBRE" if cv2.imread(chemin).mean() < 128 else "CLAIR"
        pilote = {"position": 1, "code": teinte, "name": teinte, "team": ""}
        return {"drivers": [pilote], "top3": [pilote]}

    monkeypatch.setattr(video_service, "vision_analyser_frame", fausse_vision)
    monkeypatch.setattr(
        video_service, "generate_commentary", lambda top3, **kw: top3[0]["driver"]
    )
    monkeypatch.setattr(
        video_service,
        "generer_commentaire",
        lambda data, persona: {"commentaire": data["drivers"][0]["code"]},
    )
    return dossiers


def test_deux_videos_en_parallele(analyse, tmp_path):
    videos = {
        "SOMBRE": creer_video(tmp_path / "a.avi", 30),
        "CLAIR": creer_video(tmp_path / "b.avi", 220),
    }
    taches = []
    for nom, contenu in videos.items():
        video_router.jobs[nom] = {"status": "en cours", "resultats": []}
        dossier = tmp_path / nom
        dossier.mkdir()
        (dossier / "course.avi").write_bytes(contenu)
        tache = threading.Thread(
            target=video_router._analyser, args=(nom, dossier / "course.avi", 2)
        )
        tache.start()
        taches.append(tache)
    for tache in taches:
        tache.join(timeout=30)

    for nom in videos:
        job = video_router.jobs.pop(nom)
        assert job["status"] == "terminé", job
        for resultat in job["resultats"]:
            assert resultat["drivers"][0]["code"] == nom
            assert resultat["commentary_llm"] == resultat["commentary_rag"] == nom

    assert len(analyse) == 2
    assert not any(dossier.exists() for dossier in analyse)


def test_le_tour_lu_a_l_ecran_passe_avant_l_estimation(monkeypatch):
    pilote = {"position": 1, "code": "VER", "name": "VER", "team": ""}
    monkeypatch.setattr(
        video_service,
        "vision_analyser_frame",
        lambda chemin: {"drivers": [pilote], "lap_info": {"current_lap": 23, "total_laps": 58}},
    )
    rythme = RythmeCommentaires(1)
    rythme.compteur = 1  # pas de commentaire pour cette image
    resultat = video_service.analyser_frame("x.jpg", lap=1, total_laps=1, rythme=rythme)
    assert (resultat["lap"], resultat["total_laps"]) == (23, 58)


@pytest.mark.parametrize("nb_frames, appels", [(3, 1), (40, 8), (400, 8)])
def test_nombre_d_appels_gemini_limite(nb_frames, appels):
    rythme = RythmeCommentaires(nb_frames)
    assert sum(rythme.a_commenter() for _ in range(nb_frames)) == appels
