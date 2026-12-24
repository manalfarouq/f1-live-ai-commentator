"""Lecture d'un fichier envoyé, avec une taille maximale."""
from pathlib import Path
from typing import BinaryIO

from fastapi import HTTPException

BLOC = 1024 * 1024


def copier(source: BinaryIO, destination: Path, limite_mo: int) -> None:
    """Copie par blocs et s'arrête dès que la limite est dépassée (413)."""
    taille = 0
    with destination.open("wb") as sortie:
        while bloc := source.read(BLOC):
            taille += len(bloc)
            if taille > limite_mo * BLOC:
                raise HTTPException(status_code=413, detail=f"Fichier trop lourd : {limite_mo} Mo au maximum")
            sortie.write(bloc)
