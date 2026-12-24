# Mesures

Le modèle prédit, à chaque tour, la **position à l'arrivée** d'un pilote. Un deuxième modèle donne sa **probabilité de victoire**.

## Données

| | |
|---|---|
| Source | Données publiques Ergast (résultats, tours, qualifications) |
| Entraînement | 1996 à 2019 |
| Test | 2022 et 2023, 34 courses jamais vues |
| Variables | tour, nombre de tours, position actuelle, grille, arrêts aux stands |

## Résultats

Pour les pilotes qui terminent la course :

| | MAE | R² | Début | Milieu | Fin |
|---|---|---|---|---|---|
| Référence : chacun garde sa position | 1,70 | 0,73 | 2,49 | 1,83 | **0,83** |
| **Modèle v6** | **1,67** | **0,77** | **2,37** | **1,75** | 0,93 |
| Modèle v6, grille inconnue (vidéo) | 1,68 | 0,77 | 2,39 | 1,79 | 0,91 |

Une MAE de 1,67 veut dire que le modèle se trompe en moyenne de 1,67 place. Les trois dernières colonnes donnent cette erreur par tiers de course.

**Le gain est faible.** La position actuelle dit déjà presque tout, surtout en fin de course. Pour désigner le vainqueur, le modèle est aussi précis que de miser sur le leader (score de Brier de 0,0203 dans les deux cas).

**Pourquoi pas 1,31 ?** C'est le score que le README donnait pour le modèle v5. Certaines de ses variables, comme les points au championnat, contenaient déjà le résultat de la course à prédire. [L'explication complète](adr/0001-modele-sans-fuite-de-donnees.md).

## Lecture à l'écran

Le classement est lu avec EasyOCR sur la partie gauche de l'image. Mesuré sur 12 captures de course qui n'ont pas servi à la mise au point :

| | Pilotes à la bonne place |
|---|---|
| Ancienne lecture | 150 sur 242 (62,0 %) |
| **Lecture actuelle** | **236 sur 242 (97,5 %)** |

Cinq des six erreurs venaient de pilotes absents de la liste des noms. Ils y ont été ajoutés ensuite, donc le score actuel sur ces images (241 sur 242) n'est plus un test neutre. Toutes les captures ont le même habillage télévisé : un autre affichage n'a pas été testé. La détection des drapeaux par YOLO n'a pas été mesurée.

```bash
cd backend && uv run python -m training.evaluate_reading
```

## Temps de réponse

| Étape | Médiane | P95 |
|---|---|---|
| `/predict` | 4,7 ms | 7,7 ms |
| `/f1-data/extract`, une capture | 2,6 s | |

Mesuré le 24 décembre 2026 dans Docker, sur processeur seul (4 cœurs, 2,1 GHz), sans le réseau. Presque tout le temps d'une capture est passé dans EasyOCR.

## Refaire les mesures

Les données ne sont pas versionnées. Avec `training_dataset_v2.csv` :

```bash
uv run --group training python backend/training/train_model.py data/processed/training_dataset_v2.csv
```

Les modèles et `models/metrics_v6.json` sont recréés en quelques secondes.
