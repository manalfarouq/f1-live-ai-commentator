# backend/app/services/timing/indicator_detector.py


from ultralytics import YOLO

from app.core.config import MODEL_DIR

# Paramètres
MODEL_PATH = MODEL_DIR / "yolo_f1_indicators.pt"

# Correspondance classes YOLO → noms métier
# On garde les mêmes noms qu'avant pour ne pas casser le reste du pipeline
YOLO_TO_INDICATOR = {
    "purple stopwatch icon":  "fastest_lap",
    "Yellow exclamation mark": "warning",
    "Red exclamation mark":    "danger",
    "Yellow flag":             "yellow_flag",
    "Red flag":                "red_flag",
    "Green flag":              "green_flag",
    "Safety Car":              "safety_car",
    "Virtual Safety Car":      "vsc",
    "in pit":                  "in_pit",
    "out":                     "out",
    "Checkered":               "checkered",
    "VSC ending":              "vsc_ending",
}

# Chargement du modèle
"""
On charge le modèle une seule fois au démarrage du module.
Comme ça, on ne recharge pas le .pt à chaque appel de fonction.
"""
_model: YOLO | None = None

def get_model() -> YOLO:
    global _model
    if _model is None:
        _model = YOLO(str(MODEL_PATH))
    return _model



def detect_row_indicators(image_path: str) -> list[tuple[float, str]]:
    """Indicateurs détectés par YOLO : (hauteur du centre dans l'image, nom)."""
    indicators = []
    for result in get_model()(image_path, verbose=False):
        for box in result.boxes:
            name = YOLO_TO_INDICATOR.get(result.names[int(box.cls)])
            if name:
                y_center = float(box.xyxy[0][1] + box.xyxy[0][3]) / 2
                indicators.append((y_center, name))
    return indicators
