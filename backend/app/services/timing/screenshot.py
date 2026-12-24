"""Lecture d'une capture d'écran F1 TV : classement, tour et indicateurs."""

from statistics import median

from .driver_parser import parse_driver_data
from .indicator_detector import detect_row_indicators
from .lap_parser import extract_lap_info
from .ocr_extractor import extract_text_from_image


def get_f1_data(image_path: str) -> dict:
    ocr_results = extract_text_from_image(image_path)
    return {
        "drivers": parse_driver_data(ocr_results),
        "lap_info": extract_lap_info(ocr_results),
        "indicators": detect_row_indicators(image_path),
    }


def _attribuer_indicateurs(drivers: list[dict], indicators: list[tuple[float, str]]) -> None:
    """Donne chaque indicateur au pilote de la même ligne. Ceux qui sont hors du classement sont ignorés."""
    if len(drivers) < 2:
        return
    ecarts = [b["y"] - a["y"] for a, b in zip(drivers, drivers[1:], strict=False)]
    demi_ligne = median(ecarts) / 2
    for y, nom in indicators:
        proche = min(drivers, key=lambda pilote: abs(pilote["y"] - y))
        if abs(proche["y"] - y) <= demi_ligne:
            proche["indicator"] = nom


def save_data_to_dict(f1_data: dict) -> dict:
    """Met en forme la lecture pour l'API."""
    drivers = f1_data.get("drivers", [])
    _attribuer_indicateurs(drivers, f1_data.get("indicators", []))
    drivers = [{cle: v for cle, v in pilote.items() if cle != "y"} for pilote in drivers]

    result = {
        "total_drivers": len(drivers),
        "drivers": drivers,
        "leader": drivers[0] if drivers else None,
    }
    if f1_data.get("lap_info"):
        result["lap_info"] = f1_data["lap_info"]
    return result
