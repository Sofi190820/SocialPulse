
import csv
from pathlib import Path


def nettoyer_publications(publications_valides, rejets_importation=None):
    """Supprime les doublons et rassemble tous les rejets."""

    if rejets_importation is None:
        rejets_importation = []

    publications_uniques = []
    tous_les_rejets = list(rejets_importation)

    identifiants_vus = set()

    for numero, publication in enumerate(publications_valides, start=2):

        identifiant = publication["id"].strip()

        if identifiant in identifiants_vus:
            tous_les_rejets.append({
                "ligne": publication.get("ligne", numero),
                "id": identifiant,
                "motif": "Identifiant dupliqué"
            })
            continue

        identifiants_vus.add(identifiant)
        publications_uniques.append(publication)

    return publications_uniques, tous_les_rejets


def exporter_rejets(rejets, chemin="exports/rejets.csv"):
    """Exporte les rejets dans un fichier CSV."""

    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)

    with open(
        chemin,
        mode="w",
        encoding="utf-8-sig",
        newline=""
    ) as fichier:

        champs = ["ligne", "id", "motif"]

        writer = csv.DictWriter(
            fichier,
            fieldnames=champs
        )

        writer.writeheader()

        for rejet in rejets:
            writer.writerow({
                "ligne": rejet.get("ligne", ""),
                "id": rejet.get("id", ""),
                "motif": rejet.get("motif", "")
            })

    return chemin


if __name__ == "__main__":

    try:
        from .importation import importer_publications
    except ImportError:
        from importation import importer_publications

    dossier_projet = Path(__file__).resolve().parent.parent
    fichier = dossier_projet / "data" / "publications.csv"

    publications, rejets_importation = importer_publications(fichier)

    publications_uniques, tous_les_rejets = nettoyer_publications(
        publications,
        rejets_importation
    )

    chemin_rejets = exporter_rejets(
        tous_les_rejets,
        dossier_projet / "exports" / "rejets.csv"
    )

    print("===== SOCIALPULSE : NETTOYAGE =====")
    print(f"Publications importées : {len(publications)}")
    print(f"Publications conservées : {len(publications_uniques)}")
    print(f"Nombre de rejets : {len(tous_les_rejets)}")
    print(f"Fichier des rejets : {chemin_rejets}")

    # Test avec un doublon artificiel
    test = [
        {
            "ligne": 2,
            "id": "TEST01",
            "date": "2026-12-01",
            "texte": "Première publication"
        },
        {
            "ligne": 3,
            "id": "TEST01",
            "date": "2026-12-02",
            "texte": "Publication dupliquée"
        },
        {
            "ligne": 4,
            "id": "TEST02",
            "date": "2026-12-03",
            "texte": "Autre publication"
        }
    ]

    resultat, rejets_test = nettoyer_publications(test)

    chemin_test = exporter_rejets(
        rejets_test,
        dossier_projet / "exports" / "rejets_test.csv"
    )

    print("\n===== TEST DES DOUBLONS =====")
    print(f"Publications conservées : {len(resultat)}")
    print(f"Rejets détectés : {len(rejets_test)}")
    print(f"Premier texte conservé : {resultat[0]['texte']}")
    print(f"Rapport de test : {chemin_test}")
