"""Publie sur Instagram les publications validées dont l'heure est arrivée.

Lancé chaque heure par GitHub Actions (.github/workflows/publier.yml).

Pour chaque gîte listé dans GITES, lit <gite>/publications/*.csv.
Une ligne est publiée si :
  - statut == "valide"
  - date + heure (heure de Paris) est passée depuis moins de FENETRE_HEURES
Après publication, le statut passe à "publie" et l'id Instagram est noté.

Secrets attendus (Settings > Secrets and variables > Actions) :
  IG_USER_ID_<GITE>   ex. IG_USER_ID_TROO
  IG_TOKEN_<GITE>     ex. IG_TOKEN_TROO

Option : --test  n'appelle pas Instagram, affiche seulement ce qui serait publié.
"""

import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

GITES = ["troo"]
API = "https://graph.instagram.com/v25.0"
PARIS = ZoneInfo("Europe/Paris")
FENETRE_HEURES = 6  # au-delà, une publication oubliée n'est pas rattrapée
RACINE = Path(__file__).resolve().parent.parent
CHAMPS = ["date", "heure", "photo", "legende", "statut", "instagram_id"]


def appel(methode, url, params):
    data = urllib.parse.urlencode(params).encode()
    if methode == "GET":
        req = urllib.request.Request(url + "?" + data.decode())
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Erreur Instagram {e.code} : {e.read().decode()}") from None


def publier_image(ig_id, token, image_url, legende):
    conteneur = appel("POST", f"{API}/{ig_id}/media",
                      {"image_url": image_url, "caption": legende, "access_token": token})["id"]
    for _ in range(10):  # Meta conseille de vérifier au plus 5 minutes
        etat = appel("GET", f"{API}/{conteneur}",
                     {"fields": "status_code", "access_token": token})["status_code"]
        if etat == "FINISHED":
            break
        if etat in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Conteneur {conteneur} en état {etat}")
        time.sleep(30)
    else:
        raise RuntimeError(f"Conteneur {conteneur} toujours en cours après 5 minutes")
    return appel("POST", f"{API}/{ig_id}/media_publish",
                 {"creation_id": conteneur, "access_token": token})["id"]


def url_photo(gite, photo):
    depot = os.environ.get("GITHUB_REPOSITORY", "xavier7905/gites-instagram")
    base = os.environ.get("PHOTOS_BASE_URL", f"https://raw.githubusercontent.com/{depot}/main")
    return f"{base}/{gite}/photos/{urllib.parse.quote(photo)}"


def traiter(gite, maintenant, test):
    ig_id = os.environ.get(f"IG_USER_ID_{gite.upper()}")
    token = os.environ.get(f"IG_TOKEN_{gite.upper()}")
    erreurs = 0
    for fichier in sorted((RACINE / gite / "publications").glob("*.csv")):
        with open(fichier, newline="", encoding="utf-8") as f:
            lignes = list(csv.DictReader(f))
        modifie = False
        for l in lignes:
            if l.get("statut") != "valide":
                continue
            prevu = datetime.fromisoformat(f"{l['date']}T{l['heure']}").replace(tzinfo=PARIS)
            if not (prevu <= maintenant < prevu + timedelta(hours=FENETRE_HEURES)):
                continue
            photo = RACINE / gite / "photos" / l["photo"]
            if not photo.exists():
                print(f"[{gite}] {l['date']} : photo introuvable {l['photo']}")
                erreurs += 1
                continue
            url = url_photo(gite, l["photo"])
            if test:
                print(f"[{gite}] TEST, serait publié : {l['date']} {l['heure']} {url}")
                continue
            if not (ig_id and token):
                print(f"[{gite}] secrets IG_USER_ID_{gite.upper()} / IG_TOKEN_{gite.upper()} manquants")
                return 1
            try:
                l["instagram_id"] = publier_image(ig_id, token, url, l["legende"])
                l["statut"] = "publie"
                modifie = True
                print(f"[{gite}] publié : {l['date']} {l['heure']} ({l['instagram_id']})")
            except RuntimeError as e:
                print(f"[{gite}] échec {l['date']} {l['heure']} : {e}")
                erreurs += 1
        if modifie:
            with open(fichier, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=CHAMPS, extrasaction="ignore")
                w.writeheader()
                w.writerows(lignes)
    return erreurs


def main():
    test = "--test" in sys.argv
    maintenant = datetime.now(PARIS)
    if os.environ.get("MAINTENANT"):  # pour les essais : 2027-01-03T18:10
        maintenant = datetime.fromisoformat(os.environ["MAINTENANT"]).replace(tzinfo=PARIS)
    erreurs = sum(traiter(g, maintenant, test) for g in GITES)
    sys.exit(1 if erreurs else 0)


if __name__ == "__main__":
    main()
