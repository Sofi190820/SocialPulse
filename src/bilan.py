"""Une seule chaîne de traitement pour le projet, la démo et les imports."""
import csv
import io
from collections import Counter
from datetime import date, timedelta
from .tendances import detecter_tendances, separer_periodes
from .importation import lire_flux
from .nettoyage import nettoyer_publications
from .sentiment import charger_lexique as lexique, calculer_sentiment as noter, analyser_publications


def lire_csv(contenu, separateur=",", encodage="utf-8"):
    texte = contenu.decode(encodage).removeprefix("\ufeff")
    lignes, rejets = lire_flux(io.StringIO(texte, newline=""), separateur)
    if rejets and rejets[0]["ligne"] == 1:
        raise ValueError("Fichier vide ou en-tête incorrect. Format attendu : id,date,texte")
    propres, journal = nettoyer_publications(lignes, rejets)
    return propres, sorted(journal, key=lambda r: r["ligne"])


def analyser(lignes, pos, neg):
    if pos & neg:
        raise ValueError("Mots communs aux lexiques : " + ", ".join(sorted(pos & neg)))
    return analyser_publications(lignes, pos, neg)


def filtrer(lignes, debut, fin, mot=''):
    if debut > fin:
        raise ValueError('La date de début dépasse la date de fin.')
    return [p for p in lignes if debut <= p['date'] <= fin and mot.strip().casefold() in p['texte'].casefold()]


def bilan(lignes, fin, jours, seuil):
    dernier = date.fromisoformat(fin)
    debut = (dernier - timedelta(days=2*jours-1)).isoformat()
    pivot = dernier - timedelta(days=jours-1)
    periodes = dict(debut_1=debut, fin_1=(pivot-timedelta(days=1)).isoformat(),
                    debut_2=pivot.isoformat(), fin_2=fin)
    a, b = separer_periodes(lignes, debut, jours)
    stats = detecter_tendances(lignes, debut, dict(period_days=jours, trend_threshold_percent=seuil))
    stats.sort(key=lambda r: (not r['alerte'], -r['frequence_2'], r['mot']))
    return a, b, [dict(**periodes, **r) for r in stats]


def exporter(lignes):
    tampon = io.StringIO()
    if lignes:
        writer = csv.DictWriter(tampon, fieldnames=list(lignes[0]))
        writer.writeheader()
        for ligne in lignes:
            # Éviter les formules lors de l'ouverture dans un tableur.
            writer.writerow({k: "'" + v if isinstance(v, str) and v.lstrip().startswith(('=', '+', '-', '@')) else v
                             for k, v in ligne.items()})
    return tampon.getvalue().encode('utf-8-sig')


def rapport(lignes, fin, seuil, mot=''):
    a, b, stats = bilan(lignes, fin, 7, seuil)
    debut = date.fromisoformat(fin) - timedelta(days=6)
    sentiments = Counter(p['sentiment'] for p in b)
    alertes = [f"- {r['mot']} : {r['frequence_1']} → {r['frequence_2']} ({r['statut']})"
               for r in stats if r['alerte']]
    return '\n'.join([f'Objet : SocialPulse | Bilan du {debut} au {fin}', '', 'Bonjour,', '',
        f'Filtre : {mot or "toutes les publications"}.',
        f'{len(b)} publications cette semaine, contre {len(a)} les sept jours précédents.',
        ' • '.join(f'{k} : {sentiments[k]}' for k in ('positif','négatif','neutre')),
        f'Principales alertes (nouveaux mots ou hausse > {seuil} %) :',
        *(alertes[:5] or ['Aucune alerte.']), '', 'Sofia et Rim'])
