"""Lecture du texte de la colonne de classement avec EasyOCR."""

import logging
from functools import lru_cache

import cv2
import easyocr

logger = logging.getLogger("f1.vision")

# Le classement F1 TV occupe la bande gauche de l'image
LARGEUR_CLASSEMENT = 0.28


@lru_cache
def get_reader() -> easyocr.Reader:
    logger.info("Chargement d'EasyOCR")
    return easyocr.Reader(["en"], gpu=False)


def extract_text_from_image(image_path: str) -> list:
    """Mots reconnus dans le classement : (cadre, texte, confiance)."""
    image = cv2.imread(image_path)
    if image is None:
        return []
    hauteur, largeur = image.shape[:2]
    if largeur > hauteur:  # une image en hauteur est déjà recadrée sur le classement
        image = image[:, : int(largeur * LARGEUR_CLASSEMENT)]
    return get_reader().readtext(image)
