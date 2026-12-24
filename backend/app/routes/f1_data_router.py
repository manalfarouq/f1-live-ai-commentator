import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import cv2
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.uploads import copier
from app.services.f1_db_service import get_all_races, get_driver_history, get_race_by_id, save_race_data
from app.services.llm_service import generate_commentary
from app.services.ml_service import predict
from app.services.timing.screenshot import get_f1_data, save_data_to_dict

router = APIRouter(prefix="/f1-data", tags=["F1 Data"])

HORS_COURSE = {"out", "in pit", "dnf", "dns"}


@contextmanager
def _image_temporaire(file: UploadFile) -> Iterator[str]:
    """Copie l'image dans un dossier propre à cette requête, supprimé ensuite."""
    with tempfile.TemporaryDirectory(prefix="f1_") as dossier:
        chemin = Path(dossier) / f"image{Path(file.filename or '').suffix}"
        copier(file.file, chemin, settings.MAX_IMAGE_MB)
        if cv2.imread(str(chemin)) is None:
            raise HTTPException(status_code=400, detail="Image illisible")
        yield str(chemin)


@router.post("/extract")
def extract_f1_data(
    file: UploadFile = File(...),
    save_to_db: bool = Query(False, description="Enregistrer le classement en base"),
    race_name: str | None = Query(None, max_length=100, description="Nom de la course"),
    circuit: str | None = Query(None, max_length=100, description="Nom du circuit"),
    db: Session = Depends(get_db),
):
    """Lit le classement, le tour et les indicateurs sur une capture d'écran."""
    with _image_temporaire(file) as chemin:
        f1_data = get_f1_data(chemin)
    result = save_data_to_dict(f1_data)
    if save_to_db:
        race = save_race_data(db, f1_data, race_name, circuit)
        result["saved_to_db"] = True
        result["race_id"] = race.id
    return result


@router.get("/races")
def get_races(limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    """Récupère l'historique des courses"""
    races = get_all_races(db, limit=limit)
    return {
        "total": len(races),
        "races": [
            {
                "id": race.id,
                "race_name": race.race_name,
                "circuit": race.circuit,
                "current_lap": race.current_lap,
                "total_laps": race.total_laps,
                "progress_percentage": race.progress_percentage,
                "timestamp": race.timestamp.isoformat()
            }
            for race in races
        ]
    }


@router.get("/races/{race_id}")
def get_race_details(race_id: int, db: Session = Depends(get_db)):
    """Récupère les détails d'une course spécifique"""
    race = get_race_by_id(db, race_id)

    if not race:
        raise HTTPException(status_code=404, detail="Course introuvable")

    return {
        "id": race.id,
        "race_name": race.race_name,
        "circuit": race.circuit,
        "current_lap": race.current_lap,
        "total_laps": race.total_laps,
        "progress_percentage": race.progress_percentage,
        "timestamp": race.timestamp.isoformat(),
        "positions": [
            {
                "position": pos.position,
                "driver": pos.driver,
                "team": pos.team,
                "interval": pos.interval
            }
            for pos in sorted(race.positions, key=lambda x: x.position)
        ]
    }


@router.get("/drivers/{driver_code}/history")
def get_driver_stats(
    driver_code: str,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Récupère l'historique des positions d'un pilote"""
    history = get_driver_history(db, driver_code.upper(), limit=limit)

    return {
        "driver": driver_code.upper(),
        "total_entries": len(history),
        "history": [
            {
                "race_id": pos.race_id,
                "position": pos.position,
                "team": pos.team,
                "interval": pos.interval,
                "timestamp": pos.timestamp.isoformat()
            }
            for pos in history
        ]
    }


@router.post("/analyser-et-predire")
def analyser_et_predire(
    file: UploadFile = File(...),
    circuit: str = Query("unknown", max_length=100, description="Nom du circuit"),
):
    """Capture d'écran → classement → prédictions → commentaire sur les trois premiers."""
    with _image_temporaire(file) as chemin:
        extrait = save_data_to_dict(get_f1_data(chemin))

    lap_info = extrait.get("lap_info") or {}
    predictions, ignores = [], []
    for pilote in extrait["drivers"]:
        if not pilote.get("driver"):
            continue
        ecart = pilote.get("interval") or ""
        if ecart.strip().lower() in HORS_COURSE:
            ignores.append(
                {"position": pilote["position"], "driver": pilote["driver"], "status": ecart.strip()}
            )
            continue
        # La grille n'est pas sur l'image : elle reste inconnue du modèle
        resultat = predict(
            {
                "current_position": pilote["position"],
                "lap": lap_info.get("current_lap"),
                "total_laps": lap_info.get("total_laps"),
            }
        )
        predictions.append(
            {
                "position_actuelle": pilote["position"],
                "driver": pilote["driver"],
                "team": pilote.get("team", "Unknown"),
                "circuit": circuit,
                "interval": ecart,
                "probability": resultat["probability"],
                "position_predite": resultat["position_predite"],
            }
        )

    if not predictions:
        raise HTTPException(status_code=422, detail="Aucun pilote en course lu sur l'image")

    predictions.sort(key=lambda p: p["probability"], reverse=True)
    top3 = [{**p, "position_podium": rang} for rang, p in enumerate(predictions[:3], 1)]
    return {
        "lap_info": lap_info,
        "total_drivers": len(extrait["drivers"]),
        "active_drivers": len(predictions),
        "skipped": ignores,
        "top3": top3,
        "commentary": generate_commentary(
            top3,
            lap=lap_info.get("current_lap", 0),
            total_laps=lap_info.get("total_laps", 0),
            position_predite=top3[0]["position_predite"],
            probability=top3[0]["probability"],
        ),
        "all_predictions": predictions,
    }
