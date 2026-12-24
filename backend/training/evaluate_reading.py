"""Mesure la lecture du classement sur 23 captures dont le classement a été relevé à l'œil.

Usage, depuis backend/ : uv run python -m training.evaluate_reading [mise_au_point|controle]
Le groupe « controle » n'a pas servi à écrire le lecteur : c'est lui qui donne le score publié.
"""

import json
import sys
import time
from pathlib import Path

from app.services.timing.driver_parser import parse_driver_data
from app.services.timing.ocr_extractor import extract_text_from_image

DONNEES = Path(__file__).resolve().parents[2] / "data" / "yolo"
CLASSEMENTS = Path(__file__).with_name("classements.json")


def main(groupe: str = "controle") -> None:
    captures = json.loads(CLASSEMENTS.read_text(encoding="utf-8"))[groupe]
    justes = total = 0
    durees = []
    for nom, attendu in captures.items():
        debut = time.perf_counter()
        mots = extract_text_from_image(str(DONNEES / "images" / "raw" / nom))
        durees.append(time.perf_counter() - debut)
        lus = {p["position"]: p["driver"] for p in parse_driver_data(mots)}
        bons = sum(lus.get(i) == pilote for i, pilote in enumerate(attendu.split(), 1))
        justes += bons
        total += len(attendu.split())
        print(f"{bons:>2}/{len(attendu.split())}  {nom}")
    print(f"Pilotes à la bonne place : {justes}/{total} ({justes / total:.1%})")
    print(f"Durée de lecture par image : {sum(durees) / len(durees):.1f} s")


if __name__ == "__main__":
    main(*sys.argv[1:])
