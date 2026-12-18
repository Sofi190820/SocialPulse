"""Comparaison de deux périodes successives, sur des publications déjà nettoyées."""
import json
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config.json"
MOTS_VIDES = set("""
le la les un une des de du au aux dans sur pour et ou en est ce cet cette
ces avec mon ma mes son sa ses je il elle nous vous ils elles ne pas que
qui par se plus très après ai été à
""".split())


def extraire_mots(texte):
    """Un ensemble évite de compter deux fois un mot dans une publication."""
    texte = texte.casefold()
    # Supprimer la référence artificielle ajoutée aux exemples de Rim.
    texte = re.sub(r"référence de publication\s+\d+\.?\s*$", "", texte)
    mots = re.findall(r"[^\W\d_]+", texte)
    return {mot for mot in mots if len(mot) > 1 and mot not in MOTS_VIDES}


def compter_frequences(publications):
    frequences = Counter()
    for publication in publications:
        frequences.update(extraire_mots(publication["texte"]))
    return frequences


def separer_periodes(publications, debut, jours=7):
    """Début au format AAAA-MM-JJ. Les jours sans publication comptent aussi."""
    if not isinstance(jours, int) or jours < 1:
        raise ValueError("La durée doit être un nombre entier positif.")
    debut = date.fromisoformat(debut)
    milieu = debut + timedelta(days=jours)
    fin = milieu + timedelta(days=jours)
    premiere, seconde = [], []
    for publication in publications:
        jour = date.fromisoformat(publication["date"])
        if debut <= jour < milieu:
            premiere.append(publication)
        elif milieu <= jour < fin:
            seconde.append(publication)
    return premiere, seconde


def calculer_evolution(f1, f2, seuil=50):
    """Retourne le pourcentage et le statut. None signifie sans base de calcul."""
    if f1 == 0:
        return (None, "nouveau") if f2 else (None, "absent")
    taux = 100 * (f2 - f1) / f1
    if taux > seuil:
        return taux, "tendance"
    return taux, "baisse" if taux < 0 else "non émergent"


def detecter_tendances(publications, debut, parametres=None):
    """Passer la même date de début à chaque filtre pour garder les mêmes périodes."""
    if parametres is None:
        parametres = json.loads(CONFIG.read_text(encoding="utf-8-sig"))["analysis"]
    seuil = parametres["trend_threshold_percent"]
    p1, p2 = separer_periodes(publications, debut, parametres["period_days"])
    f1, f2 = compter_frequences(p1), compter_frequences(p2)
    resultats = []
    for mot in sorted(set(f1) | set(f2)):
        taux, statut = calculer_evolution(f1[mot], f2[mot], seuil)
        resultats.append({
            "mot": mot, "frequence_1": f1[mot], "frequence_2": f2[mot],
            "evolution_pct": taux, "statut": statut,
            "alerte": statut in {"nouveau", "tendance"},
        })
    return resultats
