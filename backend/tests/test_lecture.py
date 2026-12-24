"""Lecture du classement et du tour à partir du texte reconnu à l'écran."""
import pytest
from app.services import vision_service
from app.services.timing.driver_parser import parse_driver_data
from app.services.timing.lap_parser import extract_lap_info


def mot(texte, x, y):
    return ([[x, y], [x + 30, y], [x + 30, y + 10], [x, y + 10]], texte, 0.9)


@pytest.mark.parametrize(
    "textes, attendu",
    [
        (["LAP 23 / 58"], (23, 58)),
        (["LAP 2158"], (2, 58)),  # la barre est lue comme un 1
        (["LAP 23", "/ 58"], (23, 58)),
        (["TOUR", "23 / 58"], (23, 58)),
    ],
)
def test_tour_lu_malgre_les_erreurs_de_lecture(textes, attendu):
    info = extract_lap_info([mot(t, 0, i * 20) for i, t in enumerate(textes)])
    assert (info["current_lap"], info["total_laps"]) == attendu


def test_tour_absent():
    assert extract_lap_info([mot("VER", 0, 0)]) is None


@pytest.mark.parametrize(
    "mots, pilote, ecart",
    [
        ([mot("3 HAMILTON", 0, 0)], "HAM", None),
        ([mot("3 W ALB", 0, 0), mot("+1.2", 0, 5)], "ALB", "+1.2"),
        ([mot("3", 0, 0), mot("NOR", 40, 1), mot("In Pit", 80, 2)], "NOR", "in pit"),
        ([mot("PIA Out", 0, 0)], "PIA", "out"),
        ([mot("VER", 0, 0), mot("+24", 40, 2)], "VER", "+2.4"),
        ([mot("NORRIS", 0, 0)], "NOR", None),
    ],
)
def test_pilote_lu_dans_toutes_les_presentations(mots, pilote, ecart):
    lu = parse_driver_data(mots)[0]
    assert lu["driver"] == pilote
    assert lu.get("interval") == ecart


def test_classement_d_une_image_video(monkeypatch):
    mots = [
        mot("LAP 5/50", 0, 0),
        mot("NOR", 40, 61), mot("2", 0, 60), mot("+1.204", 80, 62),
        mot("1", 0, 40), mot("VER", 40, 41),
        mot("9", 0, 90), mot("XYZ", 40, 90),  # pilote inconnu : ignoré
    ]
    monkeypatch.setattr(vision_service, "_extraire_texte", lambda chemin: (mots, None))
    monkeypatch.setattr(vision_service, "_detecter_indicateurs", lambda chemin: {"yellow_flag": True})
    lu = vision_service.analyser_frame("image.jpg")
    assert [(p["position"], p["code"], p["interval"]) for p in lu["drivers"]] == [
        (1, "VER", "LEADER"), (2, "NOR", "+1.204"),
    ]
    assert lu["lap_info"] == {"current_lap": 5, "total_laps": 50}
    assert lu["events"] == ["yellow_flag"]
