from typing import Literal

from pydantic import BaseModel, Field

from .DriverInfo import DriverInfo


class RaceDataInput(BaseModel):
    """Un événement de course à commenter."""

    event: str = Field(..., max_length=200, description="flag, pit, safety_car...")
    flag_type: str | None = Field(None, max_length=50, description="yellow, red, blue...")
    tyre_type: str | None = Field(None, max_length=50, description="soft, medium, hard...")
    lap: int | None = None
    total_laps: int | None = None
    drivers: list[DriverInfo] = Field(default_factory=list, max_length=24)
    predictions: dict = Field(default_factory=dict)
    persona: Literal["journaliste", "professeur", "ingenieur", "fan"] = "journaliste"
