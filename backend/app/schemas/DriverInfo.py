from pydantic import BaseModel


class DriverInfo(BaseModel):
    name: str
    position: int
    gap: str
    tyre: str | None = "unknown"
