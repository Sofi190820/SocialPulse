
import csv
from pathlib import Path


def nettoyer_publications(publications_valides, rejets_importation=None):
    """
    Supprime les publications ayant un identifiant déjà utilisé.

    Conserve la première publication de chaque identifiant.

    Retourne :
    - publications_uniques
    - tous_les_rejets
    """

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
    """
    Exporte tous les rejets dans un fichier CSV.
    """

    chemin = Path(chemin)

    # Créer le dossier si nécessaire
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


# Test du module
if __name__ == "__main__":

    from importation import importer_publications

    fichier = Path(__file__).resolve().parent.parent / "data" / "publications.csv"

    publications, rejets_importation = importer_publications(fichier)

    publications_uniques, tous_les_rejets = nettoyer_publications(
        publications,
        rejets_importation
    )

    chemin_rejets = exporter_rejets(tous_les_rejets)

    print("===== SOCIALPULSE : NETTOYAGE =====")
    print(f"Publications importées : {len(publications)}")
    print(f"Publications conservées : {len(publications_uniques)}")
    print(f"Nombre de rejets : {len(tous_les_rejets)}")
    print(f"Fichier des rejets : {chemin_rejets}")

    # Vérification avec un doublon artificiel
    test = [
        {"id": "TEST01", "date": "2026-12-01", "texte": "Première publication"},
        {"id": "TEST01", "date": "2026-12-02", "texte": "Publication dupliquée"},
        {"id": "TEST02", "date": "2026-12-03", "texte": "Autre publication"}
    ]

    resultat, rejets_test = nettoyer_publications(test)

    print("\n===== TEST DES DOUBLONS =====")
    print(f"Publications conservées : {len(resultat)}")
    print(f"Rejets détectés : {len(rejets_test)}")
    print(f"Premier texte conservé : {resultat[0]['texte']}")
