
import csv
from datetime import datetime
from pathlib import Path


def importer_publications(chemin_fichier):
    """Importe et valide les publications d'un fichier CSV."""

    publications_valides = []
    rejets = []

    chemin = Path(chemin_fichier)

    if not chemin.exists():
        rejets.append({
            "ligne": 0,
            "id": "",
            "motif": "Fichier introuvable"
        })
        return publications_valides, rejets

    if chemin.stat().st_size == 0:
        rejets.append({
            "ligne": 0,
            "id": "",
            "motif": "Fichier vide"
        })
        return publications_valides, rejets

    try:
        with open(
            chemin,
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as fichier:

            lecteur = csv.reader(fichier, delimiter=",")
            entete = next(lecteur, None)

            if entete != ["id", "date", "texte"]:
                rejets.append({
                    "ligne": 1,
                    "id": "",
                    "motif": "En-tête CSV incorrect"
                })
                return publications_valides, rejets

            for numero_ligne, ligne in enumerate(lecteur, start=2):

                if not ligne:
                    continue

                identifiant = ligne[0].strip() if len(ligne) > 0 else ""

                if len(ligne) != 3:
                    rejets.append({
                        "ligne": numero_ligne,
                        "id": identifiant,
                        "motif": "Nombre de colonnes incorrect"
                    })
                    continue

                identifiant = ligne[0].strip()
                date_publication = ligne[1].strip()
                texte = ligne[2].strip()

                if identifiant == "":
                    rejets.append({
                        "ligne": numero_ligne,
                        "id": identifiant,
                        "motif": "Identifiant manquant"
                    })
                    continue

                try:
                    date_valide = datetime.strptime(
                        date_publication,
                        "%Y-%m-%d"
                    )

                    if date_valide.strftime("%Y-%m-%d") != date_publication:
                        raise ValueError

                except ValueError:
                    rejets.append({
                        "ligne": numero_ligne,
                        "id": identifiant,
                        "motif": "Date invalide (format AAAA-MM-JJ)"
                    })
                    continue

                if texte == "":
                    rejets.append({
                        "ligne": numero_ligne,
                        "id": identifiant,
                        "motif": "Texte vide"
                    })
                    continue

                publication = {
                    "ligne": numero_ligne,
                    "id": identifiant,
                    "date": date_publication,
                    "texte": texte
                }

                publications_valides.append(publication)

    except (OSError, UnicodeError, csv.Error) as erreur:
        rejets.append({
            "ligne": 0,
            "id": "",
            "motif": f"Erreur de lecture : {erreur}"
        })

    return publications_valides, rejets


if __name__ == "__main__":

    fichier = Path(__file__).resolve().parent.parent / "data" / "publications.csv"

    publications, rejets = importer_publications(fichier)

    print("===== SOCIALPULSE : IMPORTATION =====")
    print(f"Publications valides : {len(publications)}")
    print(f"Lignes rejetées : {len(rejets)}")

    if rejets:
        print("\nDétail des rejets:")

        for rejet in rejets:
            print(
                f"Ligne {rejet['ligne']} | "
                f"ID : {rejet['id']} | "
                f"Motif : {rejet['motif']}"
            )
    else:
        print("\nAucun rejet. Importation réussie !")
