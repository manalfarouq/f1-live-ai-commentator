# Fiche des données

## Prédiction

| | |
|---|---|
| Fichier | `data/processed/training_dataset_v2.csv`, non versionné |
| Origine | Données publiques Ergast : résultats, tours, qualifications |
| Une ligne | Un pilote à un tour d'une course |
| Période | 1996 à 2023 |
| Colonnes utilisées | `year`, `raceId`, `lap`, `total_laps`, `current_position`, `grid_position`, `nb_pit_stops`, `final_position` |

**Colonnes écartées.** Les points, victoires et classements de la saison étaient ceux d'après la course, et les moyennes par circuit incluaient la course à prédire. [L'analyse](adr/0001-modele-sans-fuite-de-donnees.md).

**Séparation.** Par année, sans mélange : 1996 à 2019 pour apprendre, 2022 et 2023 pour mesurer.

## Lecture à l'écran

242 pilotes sur 12 captures de courses, annotés dans [classements.json](../backend/training/classements.json). Elles ont toutes le même habillage télévisé.

## Règlement

Le PDF du règlement F1 2025 n'est pas dans ce dépôt. Il faut déposer sa propre copie.
