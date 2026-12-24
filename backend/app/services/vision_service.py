"""Lecture d'une image de vidéo, avec le même lecteur que les captures d'écran."""

import logging

from app.services.timing.driver_parser import parse_driver_data
from app.services.timing.indicator_detector import detect_row_indicators
from app.services.timing.lap_parser import extract_lap_info
from app.services.timing.ocr_extractor import extract_text_from_image

logger = logging.getLogger("f1.vision")


def _detecter_indicateurs(image_path: str) -> dict[str, bool]:
    try:
        return {nom: True for _, nom in detect_row_indicators(image_path)}
    except Exception as e:  # une image sans indicateurs ne doit pas arrêter la vidéo
        logger.warning("Erreur YOLO : %s", type(e).__name__)
        return {}


def analyser_frame(image_path: str) -> dict:
    ocr_results = extract_text_from_image(image_path)
    drivers = [
        {
            "position": pilote["position"],
            "code": pilote["driver"],
            "name": pilote["driver"],
            "team": pilote["team"],
            "interval": pilote.get("interval") or ("LEADER" if pilote["position"] == 1 else ""),
        }
        for pilote in parse_driver_data(ocr_results)
    ]
    indicators = _detecter_indicateurs(image_path)
    return {
        "drivers": drivers,
        "indicators": indicators,
        "events": list(indicators),
        "lap_info": extract_lap_info(ocr_results) or {"current_lap": 0, "total_laps": 0},
        "top3": drivers[:3],
    }
