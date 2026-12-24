# Sécurité

Signale un problème en privé avec **Security → Report a vulnerability** sur GitHub, sans ouvrir d'issue publique.

Seule la dernière version est maintenue.

## Limites connues

- L'API n'a pas d'authentification. Elle est prévue pour une démonstration en local : ne la mets pas en ligne telle quelle.
- Les vidéos envoyées sont limitées à 500 Mo et les images à 10 Mo (`MAX_VIDEO_MB`, `MAX_IMAGE_MB`).
- Une question peut tenter de modifier les consignes données à Gemini. Le modèle n'a accès à aucun outil.
