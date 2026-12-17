import unittest
from src.tendances import (
    calculer_evolution, compter_frequences, detecter_tendances, separer_periodes,
)

DEBUT = "2026-12-01"
PARAMETRES = {"period_days": 7, "trend_threshold_percent": 50}


class TestTendances(unittest.TestCase):
    def test_nouveau(self):
        self.assertEqual(calculer_evolution(0, 3), (None, "nouveau"))

    def test_absent(self):
        self.assertEqual(calculer_evolution(0, 0), (None, "absent"))

    def test_seuil_exact(self):
        self.assertEqual(calculer_evolution(4, 6), (50, "non émergent"))

    def test_hausse(self):
        self.assertEqual(calculer_evolution(10, 18), (80, "tendance"))

    def test_baisse(self):
        self.assertEqual(calculer_evolution(15, 9), (-40, "baisse"))

    def test_repetition(self):
        textes = [{"texte": "École, école ! Référence de publication 001."}]
        self.assertEqual(compter_frequences(textes), {"école": 1})

    def test_dates_limites(self):
        lignes = [{"date": f"2026-12-{j:02}"} for j in (1, 7, 8, 14, 15)]
        self.assertEqual(separer_periodes(lignes, DEBUT), (lignes[:2], lignes[2:4]))

    def test_vide(self):
        self.assertEqual(detecter_tendances([], DEBUT, PARAMETRES), [])

    def test_parametres(self):
        lignes = [{"date": f"2026-12-0{j}", "texte": "service"} for j in (1, 3, 4)]
        params = {"period_days": 2, "trend_threshold_percent": 100}
        resultat = detecter_tendances(lignes, DEBUT, params)[0]
        self.assertEqual(resultat["evolution_pct"], 100)
        self.assertFalse(resultat["alerte"])

    def test_duree_invalide(self):
        with self.assertRaises(ValueError):
            separer_periodes([], DEBUT, 0)

    def test_date_invalide(self):
        with self.assertRaises(ValueError):
            separer_periodes([{"date": "2026-02-30"}], DEBUT)
