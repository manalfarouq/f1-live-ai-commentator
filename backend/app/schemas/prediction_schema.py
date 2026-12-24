from pydantic import BaseModel, Field


class PredictRequest(BaseModel):
    """État de la course pour un pilote."""

    DriverID: str = Field(..., max_length=100, description="Pilote (ex. : 'leclerc')")
    ConstructorName: str = Field("", max_length=100, description="Écurie, pour le commentaire")
    CircuitID: str = Field(..., max_length=100, description="Circuit (ex. : 'monaco')")
    Grid: int = Field(..., ge=1, le=24, description="Position de départ")
    lap: int = Field(1, ge=1, le=200, description="Tour actuel")
    total_laps: int = Field(58, ge=1, le=200, description="Nombre total de tours")
    current_position: int | None = Field(None, ge=1, le=24, description="Position actuelle")
    nb_pit_stops: int = Field(0, ge=0, le=20, description="Arrêts aux stands déjà faits")

    model_config = {
        "json_schema_extra": {
            "example": {
                "DriverID": "leclerc", "ConstructorName": "Ferrari", "CircuitID": "monaco",
                "Grid": 2, "lap": 42, "total_laps": 78, "current_position": 2, "nb_pit_stops": 1,
            }
        }
    }


class PredictResponse(BaseModel):
    driver: str
    circuit: str
    probability: float = Field(..., description="Probabilité de victoire, de 0 à 100")
    position_predite: int = Field(..., description="Position à l'arrivée, de 1 à 20")
    position_exacte: float = Field(..., description="Position prédite avant arrondi")
    prediction: str = Field(..., description="Prédiction en une phrase")
