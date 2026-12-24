# 🏎️ F1 Live AI Commentator

<div align="center">

![F1 AI Banner](https://img.shields.io/badge/F1-Live%20AI%20Commentator-e8001d?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZmlsbD0id2hpdGUiIGQ9Ik0xMiAyQzYuNDggMiAyIDYuNDggMiAxMnM0LjQ4IDEwIDEwIDEwIDEwLTQuNDggMTAtMTBTMTcuNTIgMiAxMiAyem0tMiAxNWwtNS01IDEuNDEtMS40MUwxMCAxNC4xN2w3LjU5LTcuNTlMMTkgOGwtOSA5eiIvPjwvc3ZnPg==)

[![Python](https://img.shields.io/badge/Python-3.11+-3776ab?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19-61dafb?style=flat-square&logo=react&logoColor=black)](https://reactjs.org)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ed?style=flat-square&logo=docker&logoColor=white)](https://docker.com)
[![LightGBM](https://img.shields.io/badge/LightGBM-v6-brightgreen?style=flat-square)](https://lightgbm.readthedocs.io)
[![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-4285f4?style=flat-square&logo=google&logoColor=white)](https://ai.google.dev)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

**Analyse d'une vidéo de course de F1 : lecture du classement à l'écran, prédiction du résultat et commentaires générés, appuyés sur le règlement.**

[🚀 Démarrage rapide](#-démarrage-rapide) · [📖 Documentation API](#-documentation-api) · [🧠 Modèle ML](#-modèle-ml) · [🏗️ Architecture](#️-architecture)

</div>

---

## 📋 Table des matières

- [Vue d'ensemble](#-vue-densemble)
- [Fonctionnalités](#-fonctionnalités)
- [Architecture](#️-architecture)
- [Stack technique](#-stack-technique)
- [Démarrage rapide](#-démarrage-rapide)
- [Structure du projet](#-structure-du-projet)
- [Modèle ML](#-modèle-ml)
- [Système RAG](#-système-rag)
- [Documentation API](#-documentation-api)
- [Tests](#-tests)
- [Variables d'environnement](#-variables-denvironnement)

---

## 🎯 Vue d'ensemble

**F1 Live AI Commentator** analyse une vidéo de course de Formule 1 : il lit le classement à l'écran, prédit le résultat et commente la course.

### Ce que fait le système

| Étape | Description |
|-------|-------------|
| 👁️ **Voir** | YOLOv8 détecte les drapeaux, accidents et arrêts aux stands depuis la vidéo |
| 📊 **Comprendre** | OCR extrait les positions, temps au tour et écarts depuis les graphiques TV |
| 🤖 **Prédire** | Deux modèles LightGBM entraînés sur 24 saisons prédisent la position à l'arrivée et la probabilité de victoire |
| 🗣️ **Commenter** | Un LLM commente la course dans quatre styles différents |
| 📚 **Expliquer** | RAG sur le règlement F1 2025 répond aux questions des utilisateurs |

---

## ✨ Fonctionnalités

### 🎥 Vision par ordinateur
- Détection automatique de drapeaux (jaune, rouge, vert, damier) via YOLOv8
- Extraction OCR des données de course depuis les retransmissions TV
- Suivi des arrêts aux stands et détection d'incidents

### 🤖 Machine Learning
- Position à l'arrivée : erreur moyenne de **1,67 place**, contre 1,70 si chacun gardait sa position
- Entraîné sur **24 saisons** (1996 à 2019), testé sur 2022 et 2023
- Seulement des données connues pendant la course : aucun résultat futur

### 🗣️ Commentaires générés
- **4 personas** : Journaliste, Professeur, Ingénieur, Fan
- Textes écrits par **Gemini 2.5 Flash**, avec un texte de secours s'il ne répond pas
- 8 appels Gemini au maximum par vidéo et par type de commentaire

### 📚 Chat RAG (Règlement F1)
- Base de connaissances vectorielle sur le règlement F1 2025
- Recherche sémantique via **ChromaDB** + embeddings `all-MiniLM-L6-v2`
- Réponses contextuelles en 2–4 phrases

### 🖥️ Interface
- Tableau de bord React, mis à jour pendant l'analyse de la vidéo
- Timeline interactive par tour
- Graphique d'évolution de probabilité de victoire

---

## 🏗️ Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture/container-dark.svg">
  <img src="docs/architecture/container-light.svg" alt="L'utilisateur envoie une vidéo ou une question depuis le tableau de bord React. L'API FastAPI lit l'image avec EasyOCR et YOLOv8, prédit avec LightGBM, cherche des extraits du règlement dans ChromaDB, demande le commentaire à Gemini en HTTPS et enregistre les classements dans PostgreSQL.">
</picture>

[Toutes les vues](docs/architecture/README.md) : conteneurs, entraînement et analyse d'une vidéo.

Les choix importants sont expliqués dans [docs/adr](docs/adr).

### Aperçu

![Tableau de bord : probabilité de victoire, classement lu à l'écran, tours analysés et commentaires](docs/images/tableau-de-bord.png)

Vidéo de démonstration fabriquée, sans image de course. Sans clé Gemini, l'application écrit les commentaires de secours visibles ici.

---

## 🛠️ Stack technique

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| **Backend** | FastAPI 0.110+ | API REST |
| **ML** | LightGBM | Prédiction de position |
| **LLM** | Gemini 2.5 Flash | Génération de commentaires |
| **RAG** | ChromaDB + SentenceTransformers | Base de connaissances F1 |
| **Vision** | YOLOv8 + EasyOCR | Analyse vidéo |
| **Frontend** | React + Vite | Interface utilisateur |
| **Base de données** | PostgreSQL 15 | Stockage données course |
| **Conteneurisation** | Docker Compose | Déploiement |

---

## 🚀 Démarrage rapide

### Prérequis

- Docker & Docker Compose
- Environ 10 Go d'espace disque pour l'image de l'API (PyTorch)
- Clé API Gemini ([obtenir ici](https://ai.google.dev))
- Python 3.11+ (pour le développement local)

### Avec Docker (recommandé)

```bash
# 1. Cloner le dépôt
git clone https://github.com/manalfarouq/f1-live-ai-commentator.git
cd f1-live-ai-commentator

# 2. Configurer les variables d'environnement
cp .env.example .env
# Remplir GEMINI_API_KEY et changer le mot de passe dans .env

# 3. Déposer le PDF du règlement F1
# → data/rag/f1_regles.pdf

# 4. Lancer tous les services
docker compose up --build

# 5. Accéder à l'application
# Frontend  : http://localhost:3000
# API docs  : http://localhost:8001/docs
```

### Sans Docker (développement local)

```bash
# Backend (PostgreSQL doit être lancé, avec son adresse dans DATABASE_URL)
uv sync
cd backend
uv run uvicorn app.main:app --reload --port 8001

# Frontend (autre terminal)
cd frontend
npm install
npm run dev
```

---

## 📁 Structure du projet

```
f1-live-ai-commentator/
│
├── backend/
│   ├── training/
│   │   ├── train_model.py             # Entraînement et mesure des modèles
│   │   └── evaluate_reading.py        # Mesure de la lecture à l'écran
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py              # Settings Pydantic
│   │   │   └── database.py            # Connexion PostgreSQL
│   │   ├── routes/
│   │   │   ├── prediction_router.py   # POST /predict
│   │   │   ├── commentary.py          # POST /rag/commentary
│   │   │   ├── chat_router.py         # POST /rag/chat
│   │   │   ├── f1_data_router.py      # POST /f1-data/extract
│   │   │   └── video_router.py        # POST /video/analyze
│   │   ├── services/
│   │   │   ├── features.py            # Variables du modèle
│   │   │   ├── ml_service.py          # Prédiction LightGBM
│   │   │   ├── llm_service.py         # Génération Gemini
│   │   │   ├── vision_service.py      # YOLOv8 + OCR
│   │   │   ├── video_service.py       # Pipeline vidéo
│   │   │   ├── timing/                # Lecture d'une capture du classement
│   │   │   └── rag/
│   │   │       ├── indexer.py         # PDF → ChromaDB
│   │   │       ├── retriever.py       # Recherche sémantique
│   │   │       └── augment.py         # Génération avec contexte
│   │   ├── schemas/                   # Modèles Pydantic
│   │   └── main.py                    # Point d'entrée FastAPI
│   └── tests/                         # Tests pytest
│
├── frontend/
│   └── src/
│       └── F1Dashboard.jsx            # Dashboard principal
│
├── data/
│   ├── rag/
│   │   ├── f1_regles.pdf              # Règlement F1 (à déposer)
│   │   └── chroma_db/                 # Base vectorielle (auto-générée)
│   └── processed/
│       └── training_dataset_v2.csv      # Données d'entraînement
│
├── models/
│   ├── f1_position_v6.txt             # Position à l'arrivée
│   ├── f1_victoire_v6.txt             # Probabilité de victoire
│   ├── metrics_v6.json                # Mesures des deux modèles
│   └── yolo_f1_indicators.pt          # Détection des drapeaux et indicateurs
│
├── notebooks/                         # Exploration et ancien modèle v5
├── docs/                              # Schémas d'architecture et décisions techniques
│
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🧠 Modèle ML

Le modèle prédit, à chaque tour, la **position à l'arrivée** d'un pilote. Un deuxième modèle donne sa **probabilité de victoire**.

### Données

| | |
|---|---|
| Source | Données publiques Ergast (résultats, tours, qualifications) |
| Entraînement | 1996 à 2019 |
| Test | 2022 et 2023, 34 courses jamais vues |
| Variables | tour, nombre de tours, position actuelle, grille, arrêts aux stands |

### Résultats

Pour les pilotes qui terminent la course :

| | MAE | R² | Début | Milieu | Fin |
|---|---|---|---|---|---|
| Référence : chacun garde sa position | 1,70 | 0,73 | 2,49 | 1,83 | **0,83** |
| **Modèle v6** | **1,67** | **0,77** | **2,37** | **1,75** | 0,93 |
| Modèle v6, grille inconnue (vidéo) | 1,68 | 0,77 | 2,39 | 1,79 | 0,91 |

Une MAE de 1,67 veut dire que le modèle se trompe en moyenne de 1,67 place. Les trois dernières colonnes donnent cette erreur par tiers de course.

**Le gain est faible.** La position actuelle dit déjà presque tout, surtout en fin de course. Pour désigner le vainqueur, le modèle est aussi précis que de miser sur le leader (score de Brier de 0,0203 dans les deux cas).

**Pourquoi pas 1,31 ?** C'est le score que ce README donnait pour le modèle v5. Certaines de ses variables, comme les points au championnat, contenaient déjà le résultat de la course à prédire. [L'explication complète](docs/adr/0001-modele-sans-fuite-de-donnees.md).

### Lecture à l'écran

Le classement est lu avec EasyOCR sur la partie gauche de l'image. Mesuré sur 12 captures de course qui n'ont pas servi à la mise au point :

| | Pilotes à la bonne place |
|---|---|
| Ancienne lecture | 150 sur 242 (62,0 %) |
| **Lecture actuelle** | **236 sur 242 (97,5 %)** |

Cinq des six erreurs venaient de pilotes absents de la liste des noms. Ils y ont été ajoutés ensuite, donc le score actuel sur ces images (241 sur 242) n'est plus un test neutre. Toutes les captures ont le même habillage télévisé : un autre affichage n'a pas été testé. La détection des drapeaux par YOLO n'a pas été mesurée.

```bash
cd backend && uv run python -m training.evaluate_reading
```

### Temps de réponse

| Étape | Médiane | P95 |
|---|---|---|
| `/predict` | 4,7 ms | 7,7 ms |
| `/f1-data/extract`, une capture | 2,6 s | |

Mesuré le 24 décembre 2026 dans Docker, sur processeur seul (4 cœurs, 2,1 GHz), sans le réseau. Presque tout le temps d'une capture est passé dans EasyOCR.

### Refaire les mesures

Les données ne sont pas versionnées. Avec `training_dataset_v2.csv` :

```bash
uv run --group training python backend/training/train_model.py data/processed/training_dataset_v2.csv
```

Les modèles et `models/metrics_v6.json` sont recréés en quelques secondes.

---

## 📚 Système RAG

Le système RAG (Retrieval-Augmented Generation) permet de répondre aux questions sur le règlement F1 en s'appuyant sur le PDF officiel.

### Pipeline

```
PDF F1 (f1_regles.pdf)
    ↓ pdfplumber (extraction texte)
    ↓ Découpage en chunks (500 chars, overlap 80)
    ↓ Embeddings all-MiniLM-L6-v2
    ↓ Stockage ChromaDB
         ↓
Question utilisateur
    ↓ Embedding de la question
    ↓ Recherche des 3 chunks les plus proches
    ↓ Prompt : contexte + question → Gemini 2.5 Flash
    ↓ Réponse en 2-4 phrases
```

### Exemple

```
Question : "Que signifie un drapeau jaune ?"

Réponse : "Un drapeau jaune signifie qu'il y a un danger sur ou à côté
de la piste. Dans cette zone, les dépassements sont strictement interdits
pour les pilotes. C'est une mesure de sécurité essentielle."
```

---

## 📖 Documentation API

Une fois le serveur lancé, la documentation interactive est disponible sur :
- **Swagger UI** : http://localhost:8001/docs
- **ReDoc** : http://localhost:8001/redoc

### Endpoints principaux

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| `POST` | `/predict` | Prédiction de position ML |
| `GET` | `/model-info` | Version du modèle et ses mesures |
| `POST` | `/predict-top3` | Les trois favoris parmi plusieurs pilotes, commentés |
| `GET` | `/health` | État de l'API et de la base |
| `POST` | `/f1-data/extract` | Capture d'écran → classement, tour et indicateurs |
| `POST` | `/f1-data/analyser-et-predire` | Capture d'écran → prédictions et commentaire |
| `POST` | `/rag/commentary` | Commentaire live avec persona |
| `POST` | `/rag/commentary/all` | Commentaires des 4 personas |
| `POST` | `/rag/chat` | Question → RAG → réponse |
| `POST` | `/rag/chat/stream` | Même réponse, envoyée au fur et à mesure |
| `POST` | `/video/analyze` | Analyse d'une vidéo de course |
| `GET` | `/video/status/{job_id}` | Statut d'une analyse en cours |

### Exemple : prédiction

```bash
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{
    "DriverID": "leclerc", "ConstructorName": "Ferrari", "CircuitID": "monaco",
    "Grid": 2, "lap": 42, "total_laps": 78, "current_position": 2, "nb_pit_stops": 1
  }'
```

```json
{
  "driver": "leclerc",
  "circuit": "monaco",
  "probability": 18.6,
  "position_predite": 2,
  "position_exacte": 2.15,
  "prediction": "leclerc devrait terminer 2ème à monaco"
}
```

> `probability` est la probabilité de victoire, de 0 à 100. Le nom du pilote, son écurie et le circuit servent au commentaire, pas au calcul.

### Exemple : chat RAG

```bash
curl -X POST http://localhost:8001/rag/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Que signifie un drapeau jaune ?"}'
```

```json
{
  "question": "Que signifie un drapeau jaune ?",
  "answer": "Un drapeau jaune indique un danger sur la piste..."
}
```

---

## 🧪 Tests

```bash
uv run pytest                                    # API, RAG, vidéo
uv run ruff check backend
cd frontend && npm run lint && npm run build
```

59 tests couvrent 88 % du code du backend. Ils utilisent les vrais modèles LightGBM et une base SQLite. Gemini, EasyOCR et YOLO sont simulés : aucune clé n'est nécessaire. GitHub Actions les lance à chaque pull request, puis démarre l'application complète avec Docker Compose.

---

## ⚠️ Limites

- La lecture à l'écran est mesurée sur un seul habillage télévisé, et la détection des drapeaux ne l'est pas. Une position mal lue donne une prédiction fausse.
- La qualité des réponses sur le règlement n'a pas été mesurée non plus.
- La course est analysée à partir d'une vidéo envoyée, pas d'un flux en direct.
- L'API n'a pas d'authentification. Elle est prévue pour une démonstration en local.
- Les analyses vidéo sont gardées en mémoire et perdues au redémarrage.

---

## 🔐 Variables d'environnement

Créer un fichier `.env` à la racine du projet :

```env
# API Keys
GEMINI_API_KEY=your_gemini_key_here
HF_TOKEN=your_hf_token_here          # optionnel, évite les rate limits

# Base de données
POSTGRES_USER=f1user
POSTGRES_PASSWORD=change_me
POSTGRES_DB=f1_predictions
DATABASE_URL=postgresql://f1user:change_me@db:5432/f1_predictions

# Sites autorisés à appeler l'API
CORS_ORIGINS=http://localhost:3000

# Optionnel, avec leurs valeurs par défaut
MAX_IMAGE_MB=10
MAX_VIDEO_MB=500
CHUNK_SIZE=500
CHUNK_OVERLAP=80
EMBED_MODEL=all-MiniLM-L6-v2
```

---

## 🤝 Contribution

Pour contribuer, voir [CONTRIBUTING.md](CONTRIBUTING.md). Pour signaler un problème de sécurité, voir [SECURITY.md](SECURITY.md).

---

## 📄 Licence

[MIT](LICENSE)

<div align="center">

**Auteure :** Manal FAROUQI  
**Formation :** Simplon Maghreb — Spécialisation IA 2026  
**Projet :** Fil Rouge — F1 Live AI Commentator

</div>