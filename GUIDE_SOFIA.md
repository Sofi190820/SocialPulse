# SocialPulse • Guide de validation

Ce complément s’applique sur feature/tendances. Il remplace app.py sur la branche de travail. Le code de départ reste dans Git. Conserver les fichiers config.json et src/tendances.py du dépôt.

## Démarrer sous Windows

Depuis la racine du dépôt dans PowerShell, avec Python 3.13 installé

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Si nécessaire, mettre à jour Streamlit avec la commande suivante.

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade streamlit
```

## Vérification manuelle et vidéo de 60 secondes

1. Choisir Démonstration. Montrer les 154 lignes retenues et les trois rejets, dont P001 en double. Le premier P001 reste dans la sélection.
2. Vérifier 14 jours × 11 publications = 154. Chaque jour, 4 avis positifs, 3 neutres, 4 négatifs. Les parts sont donc 36,36 %, 27,27 % et 36,36 % à l’arrondi près.
3. Rechercher robotique. Trois publications par jour pendant la deuxième semaine donnent 3 × 7 = 21. La première semaine en compte zéro. Le statut est nouveau et le pourcentage reste vide.
4. Effacer le filtre. Dans Tendances, télécharger le bilan. Une progression de 4 à 6 vaut (6 − 4) / 4 × 100 = 50 %. Au seuil de 50 %, elle ne déclenche aucune alerte.
5. Afficher le rapport hebdomadaire et télécharger le brouillon. Il indique 77 publications sur chaque semaine. Aucun courriel ne part.
6. Montrer tests/resultats.csv et les tests exécutés. Pour régénérer le tableau et les exemples depuis la racine, exécuter dans PowerShell

```powershell
$env:PYTHONPATH = "."
.\.venv\Scripts\python.exe tests/test_bilan.py
```

## Mode Projet
Revenir à Projet et effacer la recherche. Vérifier 150 publications, dont 29 négatives. Rechercher robotique et observer 14 publications. Les deux jeux passent par les mêmes modules d’importation, de nettoyage et d’analyse. Les résultats changent parce que les données et les lexiques diffèrent.
