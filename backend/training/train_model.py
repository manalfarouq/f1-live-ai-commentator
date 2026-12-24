"""Entraîne les deux modèles LightGBM de l'application et mesure leurs résultats.

Utilise seulement ce que l'application connaît vraiment pendant une course : le tour,
la position actuelle, la grille et les arrêts. Aucune colonne calculée après la course.

    uv run --group training python backend/training/train_model.py data/processed/training_dataset_v2.csv
"""
import json
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, mean_absolute_error, r2_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.features import FEATURES, build_features  # noqa: E402

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
FIN_ENTRAINEMENT = 2019
DEBUT_TEST = 2022
ABANDON = 20  # au-delà de la 20e place, le pilote n'a pas terminé la course
PART_SANS_GRILLE = 0.3  # la grille est inconnue quand on lit une vidéo
PARAMETRES = {
    "n_estimators": 300,
    "learning_rate": 0.03,
    "num_leaves": 31,
    "min_child_samples": 200,
    "subsample": 0.7,
    "subsample_freq": 1,
    "random_state": 42,
    "verbose": -1,
}


def mesures_position(reel: pd.Series, predit, avancement: pd.Series) -> dict:
    erreur = (np.asarray(predit) - reel).abs()
    tiers = pd.cut(avancement, [0, 33, 66, 101], right=False, labels=["debut", "milieu", "fin"])
    return {
        "mae": round(mean_absolute_error(reel, predit), 3),
        "r2": round(r2_score(reel, predit), 3),
        "mae_par_tiers": erreur.groupby(tiers, observed=True).mean().round(2).to_dict(),
    }


def sans_grille(lignes: pd.DataFrame) -> pd.DataFrame:
    return lignes.assign(grid_position=np.nan, positions_gained=np.nan)


def main(chemin: str) -> None:
    colonnes = ["year", "raceId", "lap", "total_laps", "current_position",
                "grid_position", "nb_pit_stops", "final_position"]
    donnees = pd.read_csv(chemin, usecols=colonnes)
    X = build_features(donnees)
    avancement = X["race_progress_pct"]
    position = donnees["final_position"]
    victoire = (position == 1).astype(int)

    entrainement = donnees["year"] <= FIN_ENTRAINEMENT
    test = donnees["year"] >= DEBUT_TEST
    a_l_arrivee = position <= ABANDON

    cachee = np.random.default_rng(42).random(len(X)) < PART_SANS_GRILLE
    X_entrainement = X.copy()
    X_entrainement.loc[cachee, ["grid_position", "positions_gained"]] = np.nan

    choix = entrainement & a_l_arrivee
    modele_position = lgb.LGBMRegressor(**PARAMETRES).fit(X_entrainement[choix], position[choix])
    modele_victoire = lgb.LGBMClassifier(**PARAMETRES).fit(
        X_entrainement[entrainement], victoire[entrainement]
    )

    vus = test & a_l_arrivee
    actuelle = donnees["current_position"]
    borne = lambda valeurs: np.clip(valeurs, 1, ABANDON)  # noqa: E731
    leader = (actuelle == 1).astype(int)
    taux_leader = victoire[entrainement & (actuelle == 1)].mean()
    resultats = {
        "test": f"{DEBUT_TEST} et après, {donnees.loc[test, 'raceId'].nunique()} courses",
        "entrainement": f"{donnees['year'].min()} à {FIN_ENTRAINEMENT}",
        "features": FEATURES,
        "position": {
            "reference_position_actuelle": mesures_position(position[vus], actuelle[vus], avancement[vus]),
            "modele": mesures_position(
                position[vus], borne(modele_position.predict(X[vus])), avancement[vus]
            ),
            "modele_sans_grille": mesures_position(
                position[vus], borne(modele_position.predict(sans_grille(X[vus]))), avancement[vus]
            ),
        },
        "victoire_brier": {
            "reference_leader_actuel": round(brier_score_loss(victoire[test], leader[test] * taux_leader), 4),
            "modele": round(brier_score_loss(victoire[test], modele_victoire.predict_proba(X[test])[:, 1]), 4),
        },
    }

    modele_position.booster_.save_model(MODEL_DIR / "f1_position_v6.txt")
    modele_victoire.booster_.save_model(MODEL_DIR / "f1_victoire_v6.txt")
    texte = json.dumps(resultats, ensure_ascii=False, indent=2)
    (MODEL_DIR / "metrics_v6.json").write_text(texte + "\n", encoding="utf-8")
    print(texte)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
