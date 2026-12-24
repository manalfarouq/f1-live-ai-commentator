import math
from pathlib import Path

import cv2

from app.services.llm_service import generate_commentary
from app.services.ml_service import predict
from app.services.rag.augment import generer_commentaire
from app.services.vision_service import analyser_frame as vision_analyser_frame

APPELS_GEMINI_MAX = 8  # par vidéo et par type de commentaire


class RythmeCommentaires:
    """
    Limite les appels Gemini d'une vidéo et garde ses derniers commentaires.
    Chaque analyse a le sien : deux vidéos ne partagent jamais leurs textes.
    """

    def __init__(self, nb_frames: int):
        self.intervalle = max(5, math.ceil(nb_frames / APPELS_GEMINI_MAX))
        self.compteur = 0
        self.llm = ""
        self.rag = ""

    def a_commenter(self) -> bool:
        """Vrai pour la première frame, puis une fois par intervalle."""
        a_commenter = self.compteur % self.intervalle == 0
        self.compteur += 1
        return a_commenter


def extraire_frames(chemin_video: str, dossier: str, intervalle_secondes: int = 2) -> list:
    """Enregistre une image toutes les `intervalle_secondes` dans `dossier`."""
    cap = cv2.VideoCapture(chemin_video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    pas = max(1, int(fps * intervalle_secondes))
    frames = []
    frame_idx = 0
    while True:
        ok, image = cap.read()
        if not ok:
            break
        if frame_idx % pas == 0:
            chemin_frame = str(Path(dossier) / f"frame_{frame_idx}.jpg")
            cv2.imwrite(chemin_frame, image)
            frames.append({"frame": chemin_frame, "timestamp": int(frame_idx / fps)})
        frame_idx += 1
    cap.release()
    return frames


def _predire(position: int | None, lap: int, total_laps: int) -> dict:
    return predict({"current_position": position or 1, "lap": lap, "total_laps": total_laps})


def _commenter(rythme, drivers, top3, events, prediction, lap, total_laps) -> None:
    """Demande à Gemini un commentaire de course et un commentaire appuyé sur le règlement."""
    pilotes = [
        {
            "driver": pilote["name"],
            "team": pilote.get("team", ""),
            "probability": _predire(pilote["position"], lap, total_laps)["probability"],
        }
        for pilote in top3
    ]
    rythme.llm = generate_commentary(
        pilotes,
        lap=lap,
        total_laps=total_laps,
        position_predite=prediction["position_predite"],
        probability=prediction["probability"],
        yolo_events=events,
    )
    rythme.rag = generer_commentaire(
        {
            "event": events[0] if events else "race",
            "lap": lap,
            "total_laps": total_laps,
            "predictions": prediction,
            "drivers": drivers,
        },
        persona="journaliste",
    )["commentaire"]


def analyser_frame(frame: str, lap: int, total_laps: int, rythme: RythmeCommentaires) -> dict:
    """Lit une image, prédit le résultat du pilote de tête et le commente.

    `lap` et `total_laps` sont des estimations : le tour lu à l'écran passe avant.
    """
    vision = vision_analyser_frame(frame)
    drivers = vision.get("drivers", [])
    events = vision.get("events", [])
    lap_info = vision.get("lap_info") or {}
    lap = lap_info.get("current_lap") or lap
    total_laps = max(lap_info.get("total_laps") or total_laps, lap)

    prediction = _predire(drivers[0]["position"] if drivers else None, lap, total_laps)
    if rythme.a_commenter():
        _commenter(rythme, drivers, vision.get("top3", []), events, prediction, lap, total_laps)

    return {
        "lap": lap,
        "total_laps": total_laps,
        "drivers": drivers,
        "indicators": vision.get("indicators", {}),
        "events": events,
        "prediction": prediction,
        "commentary_llm": rythme.llm,
        "commentary_rag": rythme.rag,
        "timestamp": 0,
    }
