"""Variables du modèle, calculées de la même façon à l'entraînement et dans l'API."""
import pandas as pd

FEATURES = [
    "lap",
    "total_laps",
    "laps_remaining",
    "race_progress_pct",
    "current_position",
    "grid_position",
    "positions_gained",
    "nb_pit_stops",
]


def build_features(courses: pd.DataFrame) -> pd.DataFrame:
    """La grille peut manquer (vidéo) : LightGBM accepte les valeurs absentes."""
    grille = courses["grid_position"].astype(float)
    return pd.DataFrame(
        {
            "lap": courses["lap"],
            "total_laps": courses["total_laps"],
            "laps_remaining": courses["total_laps"] - courses["lap"],
            "race_progress_pct": courses["lap"] / courses["total_laps"] * 100,
            "current_position": courses["current_position"],
            "grid_position": grille,
            "positions_gained": grille - courses["current_position"],
            "nb_pit_stops": courses["nb_pit_stops"],
        }
    )[FEATURES].astype(float)
