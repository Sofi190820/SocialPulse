from pathlib import Path
from streamlit.testing.v1 import AppTest
from src.bilan import lire_csv, analyser, lexique, bilan, rapport, exporter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
lignes, rejets = lire_csv((DATA / 'publications.csv').read_bytes())
publications = analyser(lignes, lexique(DATA/'positifs.txt'), lexique(DATA/'negatifs.txt'))
fin = '2026-12-14'
a, b, stats = bilan(publications, fin, 7, 50)


def test_projet_interface():
    app = AppTest.from_file(str(ROOT / 'app.py'), default_timeout=25).run()
    assert not app.exception and not app.error
    assert app.radio[0].value == 'Projet'
    total, positif, neutre, negatif = [int(m.value) for m in app.metric]
    assert total == positif + neutre + negatif == 150
    assert (positif, neutre, negatif) == (52, 69, 29)
    app.text_input[0].set_value('robotique').run()
    assert not app.exception and app.metric[0].value == '14'


def test_periodes():
    assert len(a)+len(b) == len(publications) == 150
    assert len({x['date'] for x in publications}) == 14
    assert not rejets
    mots = {r['mot']: r for r in stats}
    assert mots['robotique']['statut'] == 'nouveau'
    assert mots['robotique']['frequence_2'] == 14
    assert abs(mots['qualité']['evolution_pct'] - 200/3) < 1e-9


def test_lignes_originales():
    contenu = b'id,date,texte\nA,2026-12-01,bon\nX,2026-02-30,test\nA,2026-12-02,mauvais'
    propres, erreurs = lire_csv(contenu)
    assert [r['ligne'] for r in erreurs] == [3,4]
    assert len(propres) == 1 and propres[0]['texte'] == 'bon'


if __name__ == '__main__':
    dossier = ROOT/'resultats_projet'
    dossier.mkdir(exist_ok=True)
    (dossier/'bilan.csv').write_bytes(exporter(stats))
    (dossier/'publications.csv').write_bytes(exporter(publications))
    (dossier/'rapport.txt').write_text(rapport(publications,fin,50),encoding='utf8')
