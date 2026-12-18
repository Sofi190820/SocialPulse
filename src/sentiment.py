
import re
from pathlib import Path


def charger_lexique(chemin):
    """Charge un lexique depuis un fichier texte."""
    with open(chemin, "r", encoding="utf-8-sig") as fichier:
        mots = {
            ligne.strip().casefold()
            for ligne in fichier
            if ligne.strip()
        }

    if not mots:
        raise ValueError(f"Lexique vide : {chemin}")
    return mots


def charger_lexiques(chemin_positifs, chemin_negatifs):
    """Charge les deux lexiques et détecte les mots communs."""

    mots_positifs = charger_lexique(chemin_positifs)
    mots_negatifs = charger_lexique(chemin_negatifs)

    mots_communs = mots_positifs.intersection(mots_negatifs)

    if mots_communs:
        print("Attention : mots présents dans les deux lexiques :")
        print(", ".join(sorted(mots_communs)))
    else:
        print("Aucun mot commun entre les deux lexiques.")

    return mots_positifs, mots_negatifs


def calculer_sentiment(texte, mots_positifs, mots_negatifs):
    """Calcule le score et la classe de sentiment d'un texte."""

    score = 0
    mots_evalues = []

    # Séparer le texte en propositions
    propositions = re.split(r"[.!?;:]+", texte.casefold())

    for proposition in propositions:
        mots = re.findall(
            r"\b[\wÀ-ÖØ-öø-ÿ]+\b",
            proposition
        )

        negation_active = False

        for mot in mots:

            # Détection de la négation
            if mot in ("pas", "jamais"):
                negation_active = True
                continue

            # Déterminer la polarité du mot
            if mot in mots_positifs:
                valeur = 1
            elif mot in mots_negatifs:
                valeur = -1
            else:
                continue

            # Inverser la polarité si une négation est active
            if negation_active:
                valeur = -valeur
                negation_active = False

            score += valeur
            mots_evalues.append((mot, valeur))

    # Classification finale
    if score > 0:
        sentiment = "positif"
    elif score < 0:
        sentiment = "négatif"
    else:
        sentiment = "neutre"

    return {
        "score": score,
        "sentiment": sentiment,
        "mots_evalues": mots_evalues
    }


def analyser_publications(publications, mots_positifs, mots_negatifs):
    """Analyse le sentiment de chaque publication."""

    resultats = []

    for publication in publications:
        analyse = calculer_sentiment(
            publication["texte"],
            mots_positifs,
            mots_negatifs
        )

        resultat = publication.copy()
        resultat["score"] = analyse["score"]
        resultat["sentiment"] = analyse["sentiment"]

        resultats.append(resultat)

    return resultats


if __name__ == "__main__":

    # Chemins des fichiers
    dossier_projet = Path(__file__).resolve().parent.parent
    fichier_positifs = dossier_projet / "data" / "positifs.txt"
    fichier_negatifs = dossier_projet / "data" / "negatifs.txt"
    fichier_csv = dossier_projet / "data" / "publications.csv"

    # Charger les lexiques
    positifs, negatifs = charger_lexiques(
        fichier_positifs,
        fichier_negatifs
    )

    print(f"Nombre de mots positifs : {len(positifs)}")
    print(f"Nombre de mots négatifs : {len(negatifs)}")

    # Importer les publications
    try:
        from .importation import importer_publications
    except ImportError:
        from importation import importer_publications

    publications, rejets = importer_publications(fichier_csv)

    try:
        from .nettoyage import nettoyer_publications
    except ImportError:
        from nettoyage import nettoyer_publications
    publications, rejets = nettoyer_publications(publications, rejets)
    # Analyser les publications
    resultats = analyser_publications(
        publications,
        positifs,
        negatifs
    )

    print(f"\nPublications analysées : {len(resultats)}")

    # Afficher le nombre de publications par sentiment
    for categorie in ("positif", "négatif", "neutre"):
        nombre = sum(
            1 for resultat in resultats
            if resultat["sentiment"] == categorie
        )
        print(f"Publications {categorie}s : {nombre}")

    # Tests obligatoires de négation
    print("\n--- Tests de négation ---")

    tests = [
        ("pas satisfait", -1),
        ("pas mauvais", 1),
        ("jamais content", -1)
    ]

    for phrase, score_attendu in tests:
        resultat = calculer_sentiment(
            phrase,
            positifs,
            negatifs
        )

        statut = "OK" if resultat["score"] == score_attendu else "ERREUR"

        print(
            f"{statut} | {phrase} | "
            f"Score obtenu : {resultat['score']} | "
            f"Score attendu : {score_attendu}"
        )
