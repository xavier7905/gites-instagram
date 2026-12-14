# Outil Instagram et prospection des gîtes

- troo/ : gîte de Troô (premier gîte suivi)
  - fiche-gite.md : description du gîte, sert à rédiger les légendes
  - photos/ : photos à publier
  - publications/ : calendrier et légendes préparées

## Format du calendrier

`troo/publications/AAAA-MM.csv` : une ligne par publication (date, heure, photo, légende, statut).
Statuts : `a_valider`, `valide`, `publie`. Seules les lignes `valide` seront publiées automatiquement.
Le fichier `.md` du même nom est la version lisible, pour relire les textes avec les photos.

Les photos sont en JPEG, car l'API Instagram n'accepte que ce format.

## Publication automatique

- `outil/publier.py` : publie les lignes `valide` dont l'heure est arrivée, puis les passe en `publie`.
- `.github/workflows/publier.yml` : lance le script chaque heure.
- `.github/workflows/renouveler-jeton.yml` : prolonge le jeton Instagram chaque mois.
- `outil/GUIDE-META.md` : comment brancher un compte Instagram.

Pour tester en local sans rien publier : `MAINTENANT=2027-01-03T18:07 python outil/publier.py --test`
