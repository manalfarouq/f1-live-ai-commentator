# backend/app/services/video_service.py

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


def _commenter(rythme, drivers, top3, events, prediction, lap_reel, total_laps) -> None:
    """Demande à Gemini un commentaire de course et un commentaire appuyé sur le règlement."""
    if top3:
        predictions_list = [
            {
                "driver":      p.get("name", p.get("code", "?")),
                "team":        p.get("team", ""),
                "position":    p.get("position", i+1),
                "probability": prediction.get("probability", 50) if i == 0 else max(prediction.get("probability", 50) - (i*15), 5),
            }
            for i, p in enumerate(top3)
        ]
    else:
        predictions_list = [
            {"driver": "P1", "team": "", "position": 1, "probability": prediction.get("probability", 50)},
            {"driver": "P2", "team": "", "position": 2, "probability": 30},
            {"driver": "P3", "team": "", "position": 3, "probability": 20},
        ]

    rythme.llm = generate_commentary(
        predictions_list,
        lap=lap_reel,
        total_laps=total_laps,
        position_predite=prediction.get("position_predite", 10),
        probability=prediction.get("probability", 50),
        yolo_events=events,  # Pour passer les events YOLO au LLM en contexte
    )

    rag_data = {
        "event"      : events[0] if events else "race",
        "lap"        : lap_reel,
        "total_laps" : total_laps,
        "predictions": prediction,
        "drivers"    : drivers,
    }
    rythme.rag = generer_commentaire(rag_data, persona="journaliste")["commentaire"]


def analyser_frame(frame: str, lap: int, total_laps: int, rythme: RythmeCommentaires) -> dict:
    # 1. Vision OCR + YOLO
    vision     = vision_analyser_frame(frame)
    drivers    = vision.get("drivers", [])
    indicators = vision.get("indicators", {})
    events     = vision.get("events", [])
    top3       = vision.get("top3", [])
    lap_info   = vision.get("lap_info", {})
    lap_reel   = lap_info.get("current_lap") or lap

    # 2. ML prédiction
    race_data = {
        "lap"             : lap_reel + 1,
        "total_laps"      : total_laps,
        "current_position": drivers[0]["position"] if drivers else 1,
        "drivers"         : drivers,
        "indicators"      : indicators,
    }
    prediction = predict(race_data)

    # 3. Commentaires Gemini, à intervalle régulier
    if rythme.a_commenter():
        _commenter(rythme, drivers, top3, events, prediction, lap_reel, total_laps)

    return {
        "lap"           : lap_reel,
        "drivers"       : drivers,
        "indicators"    : indicators,
        "events"        : events,
        "prediction"    : prediction,
        "commentary_llm": rythme.llm,
        "commentary_rag": rythme.rag,
        "timestamp"     : 0,
    }
