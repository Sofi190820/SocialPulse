"""Calculs locaux et intégration facultative du module de sentiment de Rim."""
import csv
import io
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from .tendances import detecter_tendances, separer_periodes


def lire_csv(contenu):
    lecteur = csv.reader(io.StringIO(contenu.decode('utf-8-sig'), newline=''), strict=True)
    if next(lecteur, None) != ['id', 'date', 'texte']:
        raise ValueError('Fichier vide ou en-tête incorrect. Format attendu : id,date,texte')
    lignes, rejets, vus = [], [], set()
    for ligne in lecteur:
        ident = ligne[0].strip() if ligne else ''
        try:
            if len(ligne) != 3:
                raise ValueError('Nombre de colonnes incorrect')
            ident, jour, texte = map(str.strip, ligne)
            if not ident:
                raise ValueError('Identifiant absent')
            try:
                if date.fromisoformat(jour).isoformat() != jour:
                    raise ValueError
            except ValueError:
                raise ValueError('Date invalide') from None
            if not texte:
                raise ValueError('Texte vide')
            if ident in vus:
                raise ValueError('Identifiant dupliqué')
            vus.add(ident)
            lignes.append(dict(id=ident, date=jour, texte=texte))
        except ValueError as erreur:
            rejets.append(dict(ligne=lecteur.line_num, id=ident, motif=str(erreur)))
    return lignes, rejets


def lexique(chemin):
    mots = {m.strip().casefold() for m in Path(chemin).read_text(encoding='utf-8-sig').splitlines() if m.strip()}
    if not mots:
        raise ValueError(f'Lexique vide : {chemin}')
    return mots


def noter(texte, positifs, negatifs):
    score, signe = 0, 1
    for mot in re.findall(r"[^\W\d_]+|[.,!?;:]", texte.casefold()):
        if mot in '.,!?;:':
            signe = 1
        elif mot in ('pas', 'jamais'):
            signe = -1
        elif mot in positifs or mot in negatifs:
            score += signe * (1 if mot in positifs else -1)
            signe = 1
    return dict(score=score, sentiment='positif' if score > 0 else 'négatif' if score < 0 else 'neutre')


def analyser(lignes, pos, neg, module=None):
    if pos & neg:
        raise ValueError('Mots communs aux lexiques : ' + ', '.join(sorted(pos & neg)))
    if module:
        return module.analyser_publications(lignes, pos, neg)
    return [dict(p, **noter(p['texte'], pos, neg)) for p in lignes]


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
