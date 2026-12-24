# Guide d'utilisation

- [Sans Docker](#sans-docker)
- [Routes de l'API](#routes-de-lapi)
- [Questions sur le règlement](#questions-sur-le-règlement)
- [Variables d'environnement](#variables-denvironnement)
- [Où est le code](#où-est-le-code)

## Sans Docker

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

## Routes de l'API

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

La documentation interactive est sur http://localhost:8001/docs.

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

### Exemple : question sur le règlement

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

## Questions sur le règlement

Au premier démarrage, `data/rag/f1_regles.pdf` est découpé en passages de 500 caractères, transformés en vecteurs avec `all-MiniLM-L6-v2` et rangés dans ChromaDB. À chaque question, les 3 passages les plus proches partent chez Gemini, qui répond en 2 à 4 phrases.

## Variables d'environnement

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

## Où est le code

| Dossier | Contenu |
|---|---|
| `backend/app/routes/` | Routes de l'API |
| `backend/app/services/` | Lecture, prédiction, commentaire, vidéo, règlement |
| `backend/training/` | Entraînement et mesures |
| `frontend/src/` | Tableau de bord React |
| `models/` | Modèles v6, leurs mesures, et YOLO |
| `notebooks/` | Exploration et ancien modèle v5 |
