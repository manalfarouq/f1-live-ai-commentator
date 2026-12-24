from typing import Annotated

from fastapi import APIRouter
from pydantic import Field

from app.schemas.prediction_schema import PredictRequest, PredictResponse
from app.services.llm_service import generate_commentary
from app.services.ml_service import MODEL_VERSION, metrics, predict

router = APIRouter(tags=["Predictions"])


@router.post("/predict", response_model=PredictResponse)
def predict_position(request: PredictRequest):
    """Position à l'arrivée et probabilité de victoire d'un pilote."""
    resultat = predict(request.model_dump())
    position = resultat["position_predite"]
    rang = "1er" if position == 1 else f"{position}ème"
    return PredictResponse(
        driver=request.DriverID,
        circuit=request.CircuitID,
        prediction=f"{request.DriverID} devrait terminer {rang} à {request.CircuitID}",
        **resultat,
    )


@router.get("/model-info")
def get_model_info():
    """Version du modèle et ses mesures sur des courses jamais vues."""
    return {"model_type": "LightGBM", "model_version": MODEL_VERSION, **metrics()}


@router.post("/predict-top3")
def predict_top3(pilotes: Annotated[list[PredictRequest], Field(min_length=3, max_length=20)]):
    """Les trois pilotes les mieux placés pour gagner, avec un commentaire."""
    predictions = [
        {
            "driver": pilote.DriverID,
            "circuit": pilote.CircuitID,
            "team": pilote.ConstructorName,
            "grid": pilote.Grid,
            "probability": resultat["probability"],
            "position_predite": resultat["position_predite"],
        }
        for pilote in pilotes
        for resultat in [predict(pilote.model_dump())]
    ]
    top3 = sorted(predictions, key=lambda p: p["probability"], reverse=True)[:3]
    for rang, prediction in enumerate(top3, 1):
        prediction["position"] = rang
    return {"top3": top3, "commentary": generate_commentary(top3)}
