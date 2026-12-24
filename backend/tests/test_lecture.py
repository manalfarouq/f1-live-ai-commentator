"""Lecture du classement et du tour à partir du texte reconnu à l'écran."""
import pytest
from app.services import vision_service
from app.services.timing.driver_parser import parse_driver_data
from app.services.timing.lap_parser import extract_lap_info
from app.services.timing.screenshot import save_data_to_dict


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
        ([mot("VER", 0, 0), mot("+1367 H", 40, 2)], "VER", "+1.367"),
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
    monkeypatch.setattr(vision_service, "extract_text_from_image", lambda chemin: mots)
    monkeypatch.setattr(vision_service, "detect_row_indicators", lambda chemin: [(60, "yellow_flag")])
    lu = vision_service.analyser_frame("image.jpg")
    assert [(p["position"], p["code"], p["interval"]) for p in lu["drivers"]] == [
        (1, "VER", "LEADER"), (2, "NOR", "+1.204"),
    ]
    assert (lu["lap_info"]["current_lap"], lu["lap_info"]["total_laps"]) == (5, 50)
    assert lu["events"] == ["yellow_flag"]


def colonne(lignes, pas=26):
    """Une colonne de classement : [numéro lu ou None, pilote lu]."""
    mots = []
    for i, (numero, pilote) in enumerate(lignes):
        if numero:
            mots.append(mot(numero, 60, i * pas))
        if pilote:
            mots.append(mot(pilote, 115, i * pas + 1))
    return mots


def classement(mots):
    return {p["position"]: p["driver"] for p in parse_driver_data(mots)}


@pytest.mark.parametrize(
    "lignes",
    [
        [(None, "VER"), (None, "RUS"), (None, "NOR"), (None, "P8 HAD")],  # aucun numéro lu
        [("1", "VER"), ("2", "RUS"), (None, "NOR"), ("4", "HAD")],
        [("1", "VER"), ("7", "RUS"), ("3", "NOR"), ("4", "HAD")],  # le 2 est lu 7
        [(None, "VERSTAPPEN"), (None, "W RUSSELL"), ("3", "NORRIS"), (None, "Had")],
    ],
)
def test_les_numeros_mal_lus_ne_decalent_pas_le_classement(lignes):
    assert classement(colonne(lignes)) == {1: "VER", 2: "RUS", 3: "NOR", 4: "HAD"}


def test_un_pilote_non_lu_laisse_sa_place_vide():
    lignes = [("1", "VER"), (None, "RUS"), (None, None), (None, "NOR"), (None, "OcO")]
    assert classement(colonne(lignes)) == {1: "VER", 2: "RUS", 4: "NOR", 5: "OCO"}


def test_un_tour_de_sortie_n_est_pas_un_abandon():
    lu = parse_driver_data([mot("RUS", 115, 0), mot("Out Lap $", 158, 0)])[0]
    assert "interval" not in lu


def test_un_indicateur_va_au_pilote_de_sa_ligne():
    pilotes = parse_driver_data(colonne([("1", "VER"), ("2", "RUS"), ("3", "NOR")]))
    lu = save_data_to_dict({"drivers": pilotes, "indicators": [(32, "fastest_lap"), (400, "warning")]})
    assert [p.get("indicator") for p in lu["drivers"]] == [None, "fastest_lap", None]
