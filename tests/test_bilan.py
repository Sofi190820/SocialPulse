import csv
import io
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from src.bilan import lire_csv, lexique, analyser, bilan, exporter, filtrer, rapport, noter
from src.tendances import calculer_evolution

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / 'demo'
brut, rejets = lire_csv((DEMO / 'publications.csv').read_bytes())
pos, neg = [lexique(DEMO / nom) for nom in ('positifs.txt','negatifs.txt')]
donnees = analyser(brut, pos, neg)
fin = '2026-12-14'
a,b,stats = bilan(donnees, fin, 7, 50)


def cas():
    mots = ['pas satisfait','pas mauvais','jamais content']
    yield 'Normal','Démo sur 14 jours','154 / 14',f'{len(donnees)} / {len(set(p["date"] for p in donnees))}'
    yield 'Normal',', '.join(mots),'-1 / 1 / -1',' / '.join(str(noter(m,pos,neg)['score']) for m in mots)
    yield 'Normal','ROBOTIQUE du 8 au 14','21',str(len(filtrer(donnees,'2026-12-08',fin,'ROBOTIQUE')))
    yield 'Limite','P001 répété ligne 156','1 / 156',f'{sum(p["id"]=="P001" for p in donnees)} / {rejets[0]["ligne"]}'
    yield 'Limite','Robotique de 0 à 21','nouveau',next(r['statut'] for r in stats if r['mot']=='robotique')
    yield 'Limite','4 à 6, seuil 50 %','50 / non émergent','%g / %s' % calculer_evolution(4,6)
    yield 'Erreur','2026-02-30','Date invalide (format AAAA-MM-JJ)',rejets[1]['motif']
    yield 'Erreur','Texte blanc','Texte vide',rejets[2]['motif']


@pytest.mark.parametrize('type_cas,entree,attendu,obtenu', list(cas()))
def test_scenario(type_cas, entree, attendu, obtenu):
    assert attendu == obtenu


def test_csv_rapport():
    lignes = list(csv.DictReader(io.StringIO(exporter(stats).decode('utf-8-sig'))))
    r = next(x for x in lignes if x['mot']=='robotique')
    assert (r['frequence_1'],r['frequence_2'],r['statut']) == ('0','21','nouveau')
    msg = rapport(donnees,fin,50)
    assert '77 publications cette semaine, contre 77' in msg and 'robotique' in msg
    assert 'positif : 28' in msg and 'neutre : 21' in msg and 'négatif : 28' in msg


def test_erreurs(tmp_path):
    with pytest.raises(ValueError):
        lire_csv(b'')
    with pytest.raises(ValueError):
        filtrer(donnees, fin, '2026-12-01')
    with pytest.raises(FileNotFoundError):
        lexique(tmp_path/'absent.txt')
    vide = tmp_path/'vide.txt'
    vide.write_text('')
    with pytest.raises(ValueError):
        lexique(vide)


def test_interface():
    app = AppTest.from_file(str(ROOT/'app.py'), default_timeout=20).run()
    app.radio[0].set_value('Démonstration').run()
    assert not app.exception and [m.value for m in app.metric] == ['154','56','42','56']
    app.text_input[0].set_value('Robotique').run()
    assert not app.exception and app.metric[0].value == '21'
    app.text_input[0].set_value('zzzabsent').run()
    assert not app.exception and any('Aucun résultat' in m.value for m in app.info)


if __name__ == '__main__':
    with (ROOT/'tests/resultats.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['Type','Entrée','Attendu','Obtenu','Verdict'])
        for row in cas():
            w.writerow([*row,'OK' if row[2]==row[3] else 'Erreur'])
    (DEMO/'bilan.csv').write_bytes(exporter(stats))
    (DEMO/'rapport.txt').write_text(rapport(donnees,fin,50),encoding='utf-8')
