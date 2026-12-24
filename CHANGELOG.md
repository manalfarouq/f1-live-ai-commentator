# Changelog

## Non publié

### Modifié

- README plus court : schéma animé, graphique des résultats, sans emojis. Le détail est dans `docs/utilisation.md`.
- Schémas d'architecture : textes plus grands, modèles indiqués comme composants de l'API.

### Ajouté

- Fiche du modèle et fiche des données.
- Modèles d'issue et de pull request, mise à jour mensuelle des actions GitHub.

## 1.1.0 (2026-12-24)

### Modifié

- Lecture du classement à l'écran : 97,5 % des pilotes à la bonne place au lieu de 62,0 %, sur 12 captures jamais utilisées pour la mise au point. Elle prend environ 2,6 s par image au lieu de 7 s.
- Image Docker sans bibliothèques graphiques inutiles.

### Ajouté

- Mesure de la lecture : `backend/training/evaluate_reading.py`.
- CI : démarrage de l'application complète avec Docker Compose.
- Schémas d'architecture (D2), guide de contribution et politique de sécurité.

### Corrigé

- Tableau de bord : le nom du Grand Prix, les températures et la chronologie étaient des valeurs fixes. Il n'affiche plus que ce qui vient de l'analyse.
- « Out Lap » n'est plus pris pour un abandon.

## 1.0.0 (2026-12-24)

### Modifié

- Modèle v6 : il n'utilise que des données connues pendant la course. Les scores du modèle v5 (MAE 1,31 et R² 0,86) étaient trop bons à cause d'une fuite de données. Voir [la décision](docs/adr/0001-modele-sans-fuite-de-donnees.md).
- `probability` est maintenant une vraie probabilité de victoire.
- `/predict` n'attend plus `Rain`, `Round` ni `Season`, qui ne changeaient pas ou presque pas le résultat.
- Les erreurs renvoient un code HTTP d'erreur (400, 404, 413, 422) au lieu de 200.
- Image Docker : utilisateur sans droits d'administration, frontend compilé et servi par nginx.
- Dépendances : 194 paquets au lieu de 401.

### Ajouté

- `/health`, journal des requêtes avec leur durée, taille maximale des fichiers envoyés.
- Script d'entraînement et de mesure : `backend/training/train_model.py`.

### Corrigé

- Vidéo : le nombre de tours lu à l'écran était ignoré.
- Vidéo : les probabilités du 2e et du 3e étaient inventées à partir de celle du 1er.
- Une capture sans numéro de tour faisait échouer l'enregistrement.

### Supprimé

- Anciens modèles, `requirements.txt` en double, `init.sql`, routes `/f1-data/test` et `/f1-data/debug`.
