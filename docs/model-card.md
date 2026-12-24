# Fiche du modèle : position à l'arrivée et victoire (v6)

| | |
|---|---|
| Type | Deux modèles LightGBM : une régression (place) et une classification (victoire) |
| Entrées | Tour, nombre de tours, position actuelle, grille (facultative), arrêts aux stands |
| Entraînement | Saisons 1996 à 2019 |
| Test | 34 courses de 2022 et 2023 |
| Fichiers | `models/f1_position_v6.txt`, `models/f1_victoire_v6.txt` |
| Code | [train_model.py](../backend/training/train_model.py), [features.py](../backend/app/services/features.py) |

## Usage prévu

Illustrer une course dans une démonstration. Pas de pari, ni de décision d'équipe.

## Résultats

| Sur les pilotes à l'arrivée | Erreur moyenne | R² |
|---|---|---|
| Chacun garde sa position | 1,70 place | 0,73 |
| **Modèle v6** | **1,67 place** | **0,77** |

Victoire : score de Brier de 0,0203, identique à celui de miser sur le leader. [Détail par tiers de course](mesures.md).

## Limites

- Dans le dernier tiers de la course, garder la position actuelle est une meilleure prédiction (0,83 contre 0,93).
- Le modèle ignore les écarts, les pneus, la météo, les abandons à venir et la voiture de sécurité.
- Les places sont mesurées sur les pilotes qui finissent la course : le modèle ne prédit pas les abandons.
- Le nom du pilote et l'écurie n'entrent pas dans le calcul.

## Autres modèles utilisés

EasyOCR et `all-MiniLM-L6-v2` sont employés tels quels. YOLOv8 (`models/yolo_f1_indicators.pt`) détecte les drapeaux : ses performances n'ont pas été mesurées.
