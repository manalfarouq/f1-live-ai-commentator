# Changelog

## 1.0.0 (non publiée)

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
