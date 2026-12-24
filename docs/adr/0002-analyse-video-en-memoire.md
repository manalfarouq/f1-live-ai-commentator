# 2. Suivi des analyses vidéo en mémoire

- Statut : accepté
- Date : 24 décembre 2026

## Contexte

Analyser une vidéo prend plusieurs minutes. L'API répond tout de suite avec un identifiant, puis le tableau de bord demande l'avancement.

## Alternatives

- Redis et Celery : les analyses survivent à un redémarrage, mais il y a deux services de plus à lancer.
- Attendre la fin dans la même requête : plus simple, mais la connexion serait coupée avant la fin.

## Décision

Garder les 50 dernières analyses dans la mémoire de l'API, sans file d'attente externe (Redis, Celery). Chaque analyse a son propre dossier temporaire, supprimé à la fin.

## Conséquences

- Rien de plus à installer pour une démonstration.
- Une analyse est perdue si l'API redémarre, et l'API doit tourner avec un seul processus.
- Avec plusieurs utilisateurs en même temps, il faudrait une file d'attente et un stockage partagé.
