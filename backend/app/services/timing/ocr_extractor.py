# backend/app/services/timing/ocr_extractor.py


import cv2
import easyocr

reader = None

def init_reader():
    """Initialise le lecteur OCR une seule fois"""
    global reader
    if reader is None:
        reader = easyocr.Reader(['en'], gpu=False)
    return reader

def extract_text_from_image(image_path: str) -> list:
    """
    Extrait tout le texte d'une image F1
    """
    ocr_reader = init_reader()
    image = cv2.imread(image_path)
    results = ocr_reader.readtext(image, detail=1, paragraph=False)
    return results
