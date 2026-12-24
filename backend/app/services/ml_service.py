"""Prédictions LightGBM : position à l'arrivée et probabilité de victoire.

Les mesures des deux modèles sont dans models/metrics_v6.json.
"""
import json
from functools import lru_cache

import lightgbm as lgb
import numpy as np
import pandas as pd

from app.core.config import MODEL_DIR
from app.services.features import build_features

MODEL_VERSION = "v6"
TOURS_PAR_DEFAUT = 58


@lru_cache
def _modeles() -> tuple[lgb.Booster, lgb.Booster]:
    return (
        lgb.Booster(model_file=MODEL_DIR / f"f1_position_{MODEL_VERSION}.txt"),
        lgb.Booster(model_file=MODEL_DIR / f"f1_victoire_{MODEL_VERSION}.txt"),
    )


@lru_cache
def metrics() -> dict:
    return json.loads((MODEL_DIR / f"metrics_{MODEL_VERSION}.json").read_text(encoding="utf-8"))


def predict(data: dict) -> dict:
    """Prédit à partir de l'état de la course.

    Sans position actuelle, la grille est utilisée. Une grille inconnue reste absente :
    le modèle a appris à s'en passer.
    """
    grille = data.get("Grid")
    position = data.get("current_position") or grille
    if position is None:
        raise ValueError("Il faut la position actuelle ou la grille de départ")

    total = data.get("total_laps") or TOURS_PAR_DEFAUT
    course = pd.DataFrame(
        [
            {
                "lap": min(data.get("lap") or 1, total),
                "total_laps": total,
                "current_position": position,
                "grid_position": np.nan if grille is None else grille,
                "nb_pit_stops": data.get("nb_pit_stops") or 0,
            }
        ]
    )
    X = build_features(course)
    modele_position, modele_victoire = _modeles()
    position_predite = float(np.clip(modele_position.predict(X)[0], 1, 20))
    probabilite = float(modele_victoire.predict(X)[0]) * 100

    return {
        "probability": round(probabilite, 1),
        "position_predite": round(position_predite),
        "position_exacte": round(position_predite, 2),
    }
