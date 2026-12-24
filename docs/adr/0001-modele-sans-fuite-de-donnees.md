# 1. Modèle sans fuite de données

- Statut : accepté
- Date : 24 décembre 2026

## Contexte

Le modèle v5 affichait une erreur moyenne (MAE) de 1,31 place et un R² de 0,86 sur les courses de 2022 et après. Une relecture a trouvé deux problèmes.

**Des colonnes connaissaient déjà le résultat.**

- Les points, le classement et les victoires de la saison étaient ceux d'après la course : ils correspondent au classement d'après la course dans 96 % des cas depuis 2005.
- Les moyennes par circuit étaient calculées sur toutes les années, la course à prédire comprise.

**L'application ne connaît pas la plupart de ces colonnes.** Sur 43, l'API n'en recevait que quelques-unes et remplaçait les autres par des valeurs fixes.

| Sur les mêmes courses de test (2022 et 2023) | MAE | R² |
|---|---|---|
| v5, score publié | 1,31 | 0,86 |
| v5 réentraîné sans les fuites | 1,46 | 0,83 |
| Référence : chaque pilote garde sa position actuelle | 1,70 | 0,73 |
| v5 avec les données de l'exemple `/predict` | 3,26 | 0,39 |

Dans l'application, le modèle v5 faisait donc moins bien que de ne rien prédire du tout.

## Alternatives

- Garder v5 et corriger ses fuites : l'application ne connaît toujours pas la plupart de ses colonnes.
- Retirer le modèle et afficher la position actuelle : presque aussi précis, mais sans probabilité ni prise en compte de la grille.

## Décision

Entraîner un modèle v6 avec les seules données que l'application connaît pendant la course : tour, nombre de tours, position actuelle, grille et arrêts aux stands. La grille peut manquer, car elle n'est pas visible sur une vidéo.

Le calcul des variables est partagé entre l'entraînement et l'API (`app/services/features.py`), pour qu'ils ne puissent plus diverger.

Un deuxième modèle donne la probabilité de victoire. Avant, ce chiffre était déduit de la position prédite et n'était pas une probabilité.

## Conséquences

- MAE de 1,67 et R² de 0,77, mesurés dans les conditions de l'application.
- Le gain sur la référence est faible : 0,03 place en moyenne. Dans le dernier tiers de la course, la position actuelle reste la meilleure prédiction (0,83 contre 0,93).
- Pour la victoire, le modèle est aussi précis que de miser sur le leader (score de Brier de 0,0203 pour les deux).
- Un vrai progrès demanderait des données en direct : écarts, pneus, rythme.
- Les modèles sont enregistrés au format texte de LightGBM et non plus en pickle, qui peut exécuter du code au chargement.
