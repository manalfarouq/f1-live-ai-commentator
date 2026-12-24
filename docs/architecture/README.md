# Architecture

| Vue | Question |
|---|---|
| [Conteneurs](#conteneurs) | De quoi le système est-il fait ? |
| [Entraînement et analyse](#entraînement-et-analyse) | D'où vient une prédiction ? |

Contour violet : modèles et LLM. Bleu : services. Vert : données. Tirets : élément externe.

## Conteneurs

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="container-dark.svg">
  <img src="container-light.svg" alt="L'utilisateur envoie une vidéo ou une question depuis le tableau de bord React. L'API FastAPI lit l'image avec EasyOCR et YOLOv8, prédit avec LightGBM, cherche des extraits du règlement dans ChromaDB, demande le commentaire à Gemini en HTTPS et enregistre les classements dans PostgreSQL.">
</picture>

ChromaDB et les trois modèles sont des composants de l'API, pas des conteneurs : ils tournent dans son processus. Seul Gemini est externe.

## Entraînement et analyse

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="pipeline-dark.svg">
  <img src="pipeline-light.svg" alt="Entraînement hors ligne : jeu de données, variables connues pendant la course, deux modèles LightGBM, évaluation sur 34 courses jamais vues. Analyse d'une vidéo : une image toutes les deux secondes, lecture à l'écran, prédiction, commentaire.">
</picture>

L'entraînement se lance à la main ([train_model.py](../../backend/training/train_model.py)). L'API ne fait que lire les deux fichiers de `models/`.

## Décisions techniques

- [Modèle sans fuite de données](../adr/0001-modele-sans-fuite-de-donnees.md)
- [Suivi des analyses vidéo en mémoire](../adr/0002-analyse-video-en-memoire.md)

## Modifier un schéma

Les sources sont les fichiers `.d2`. Après une modification, lancer `./render.sh` ([D2](https://d2lang.com) 0.7). Icônes : [Lucide](https://lucide.dev) (ISC) et [Simple Icons](https://simpleicons.org) (CC0).
