"""Comportement du vrai modèle, sans l'API."""
import pytest
from app.services.ml_service import predict


def test_la_grille_peut_manquer():
    resultat = predict({"current_position": 3, "lap": 20, "total_laps": 58})
    assert 1 <= resultat["position_predite"] <= 20


def test_la_grille_remplace_une_position_actuelle_absente():
    assert predict({"Grid": 4})["position_predite"] >= 1
    with pytest.raises(ValueError):
        predict({"lap": 3})


def test_un_leader_en_fin_de_course_a_plus_de_chances_qu_au_depart():
    depart = predict({"current_position": 1, "lap": 1, "total_laps": 58})
    fin = predict({"current_position": 1, "lap": 57, "total_laps": 58})
    assert depart["probability"] < fin["probability"]
    assert fin["probability"] > 80


def test_les_probabilites_de_victoire_ont_un_total_plausible():
    total = sum(
        predict({"current_position": p, "lap": 30, "total_laps": 58})["probability"]
        for p in range(1, 21)
    )
    assert 70 < total < 130
