# F1 Live AI Commentator

[![CI](https://github.com/manalfarouq/f1-live-ai-commentator/actions/workflows/ci.yml/badge.svg)](https://github.com/manalfarouq/f1-live-ai-commentator/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB)](https://www.python.org/)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-4F5B6B)](LICENSE)

**Une vidéo de course montre un classement, pas ce qu'il annonce. Cette application le lit à l'écran, prédit l'arrivée et commente la course.**

Elle analyse une vidéo envoyée, pas un flux en direct.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-dark.svg">
  <img src="docs/assets/workflow-light.svg" alt="Animation : la vidéo est découpée en images, EasyOCR et YOLOv8 lisent l'écran, LightGBM prédit l'arrivée, Gemini écrit le commentaire et le tableau de bord se met à jour.">
</picture>

## Vue d'ensemble

- **Lire** : classement, tour, écarts et drapeaux, avec EasyOCR et YOLOv8.
- **Prédire** : place à l'arrivée et probabilité de victoire, avec deux modèles LightGBM entraînés sur 24 saisons.
- **Commenter** : quatre styles de commentaire, écrits par Gemini.
- **Expliquer** : réponses aux questions sur le règlement F1 2025, à partir du PDF officiel.

## Démonstration

![Tableau de bord : probabilité de victoire, classement lu à l'écran, tours analysés et commentaires](docs/images/tableau-de-bord.png)

Vidéo fabriquée pour la démonstration, sans image de course. Sans clé Gemini, l'application écrit les commentaires de secours visibles ici.

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture/container-dark.svg">
  <img src="docs/architecture/container-light.svg" alt="L'utilisateur envoie une vidéo ou une question depuis le tableau de bord React. L'API FastAPI lit l'image avec EasyOCR et YOLOv8, prédit avec LightGBM, cherche des extraits du règlement dans ChromaDB, demande le commentaire à Gemini en HTTPS et enregistre les classements dans PostgreSQL.">
</picture>

[Toutes les vues](docs/architecture/README.md) : conteneurs, entraînement et analyse d'une vidéo.

## Démarrage rapide

Il faut Docker, une [clé Gemini](https://aistudio.google.com/apikey) et environ 10 Go de disque pour PyTorch.

```bash
git clone https://github.com/manalfarouq/f1-live-ai-commentator.git
cd f1-live-ai-commentator
cp .env.example .env      # puis GEMINI_API_KEY et le mot de passe
docker compose up --build
```

Le tableau de bord est sur http://localhost:3000 et l'API sur http://localhost:8001/docs. Pour les questions sur le règlement, déposer d'abord le PDF dans `data/rag/f1_regles.pdf`.

Le [guide d'utilisation](docs/utilisation.md) contient l'installation sans Docker, les routes de l'API et les variables.

## Résultats

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/resultats-dark.svg">
  <img src="docs/assets/resultats-light.svg" alt="Pilotes lus à la bonne place : 62,0 % avant, 97,5 % avec la version 1.1. Erreur moyenne à l'arrivée : 1,70 place si chacun garde sa position, 1,67 avec le modèle v6.">
</picture>

| | Résultat |
|---|---|
| Lecture à l'écran, 12 captures jamais vues | 236 pilotes sur 242 à la bonne place |
| Prédiction, 34 courses jamais vues | erreur de 1,67 place, R² de 0,77 |
| `/predict` | 4,7 ms, p95 7,7 ms |
| Lecture d'une capture, sur processeur | 2,6 s |

**Le gain du modèle est faible** : la position actuelle dit déjà presque tout, surtout en fin de course. Pour le vainqueur, il fait aussi bien que de miser sur le leader. [Mesures détaillées](docs/mesures.md) · [Fiche du modèle](docs/model-card.md) · [Fiche des données](docs/data-card.md)

## Décisions techniques

| Décision | Pourquoi |
|---|---|
| [Modèle sans fuite de données](docs/adr/0001-modele-sans-fuite-de-donnees.md) | L'ancien score de 1,31 utilisait des données d'après la course |
| [Analyses gardées en mémoire](docs/adr/0002-analyse-video-en-memoire.md) | Rien de plus à installer pour une démonstration |

## Tests et qualité

```bash
uv run pytest
uv run ruff check backend
cd frontend && npm run lint && npm run build
```

59 tests couvrent 88 % du backend, avec les vrais modèles LightGBM. Gemini, EasyOCR et YOLO sont simulés : aucune clé n'est nécessaire. GitHub Actions les lance à chaque pull request, puis démarre l'application complète avec Docker Compose.

## Limites

- Un seul habillage télévisé a été mesuré. Une position mal lue donne une prédiction fausse.
- La détection des drapeaux et la qualité des réponses sur le règlement n'ont pas été mesurées.
- L'API n'a pas d'authentification : elle est prévue pour une démonstration en local.
- Les analyses vidéo sont perdues au redémarrage.

## Documentation

[Guide d'utilisation](docs/utilisation.md) · [Architecture](docs/architecture/README.md) · [Mesures](docs/mesures.md) · [Changements](CHANGELOG.md) · [Contribuer](CONTRIBUTING.md) · [Sécurité](SECURITY.md)

## Licence

[MIT](LICENSE). Projet fil rouge de Manal Farouqi, formation IA de Simplon Maghreb, 2026.
