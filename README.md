# SocialPulse
**Sofia Hassani Idrissi et Rim Matroufi · ENSET Mohammedia · Big Data et Cloud Computing**

SocialPulse analyse des publications en français à partir de fichiers locaux. Dans le jeu Projet, le mot « robotique » apparaît dans 14 publications du 8 au 14 décembre 2026 et dans aucune la semaine précédente.

## Lancement sous Windows
Extraire l’archive, ouvrir le dossier contenant app.py dans VS Code puis exécuter dans PowerShell avec Python 3.13 installé.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Ouvrir l’adresse locale affichée dans le terminal. Utiliser Ctrl+C pour arrêter le serveur. Seule l’installation des bibliothèques nécessite Internet.

## Utilisation
- Projet charge les fichiers de data/. Démonstration utilise demo/ et inclut des rejets volontaires. Importer un CSV permet de choisir un autre fichier et les lexiques.
- Le format par défaut est un CSV UTF-8 avec l’en-tête exact `id,date,texte`. Exemple de ligne valide : `P001,2026-12-01,"Service rapide, merci"`. Un identifiant doit être unique. Le premier enregistrement valide est conservé.
- Ouvrir Qualité des données pour consulter les numéros des lignes rejetées et télécharger leur journal. Les lignes entièrement blanches sont ignorées.
- Sélectionner les dates incluses et éventuellement un fragment de texte. L’onglet Vue d’ensemble présente le nombre de publications et les parts par sentiment. Le bouton de pourcentage change l’unité du graphique quotidien.
- Tendances compare les deux dernières périodes complètes de la plage. Le filtre de texte s’applique aux deux périodes. Le seuil est réglable dans la barre latérale. Les dates du fichier source doivent couvrir les deux périodes.
- Télécharger le bilan dans Tendances et les lignes individuelles dans Publications. Rapport hebdomadaire prépare un message local sur les 7 derniers jours comparés aux 7 précédents, sans envoyer de courriel.

## Calculs et validation
Les fichiers positifs.txt et negatifs.txt contiennent un terme par ligne. Le traitement ignore la casse et les doublons, et signale les conflits. Chaque terme reconnu vaut +1 ou −1. « pas » et « jamais » inversent le prochain terme reconnu dans la proposition. Un score nul donne une publication neutre.

Pour un mot, chaque publication compte au plus une fois. La variation vaut 100 × (F2 − F1) / F1. Si F1 vaut zéro, une apparition donne « nouveau » et aucun pourcentage. Une hausse égale au seuil ne déclenche aucune alerte.

| Jeu | Valides | Rejets | Positifs | Neutres | Négatifs | Robotique S1 → S2 |
|---|---:|---:|---:|---:|---:|---:|
| Projet | 150 | 0 | 52 | 69 | 29 | 0 → 14 |
| Démonstration | 154 | 3 | 56 | 42 | 56 | 0 → 21 |

Vérification manuelle du projet : 52 + 69 + 29 = 150. Le mot « qualité » passe de 6 à 10 publications. La hausse vaut 100 × (10 − 6) / 6 ≈ 66,67 %, au-dessus du seuil de 50 %. La deuxième semaine compte 28 + 35 + 10 = 73 publications, contre 77 la première.

Les tests de référence supposent les fichiers d’origine. tests/resultats.csv documente huit scénarios. resultats_projet/ fournit les exports et le rapport. Voir GUIDE_SOFIA.md pour la démonstration.

## Organisation et limites
- app.py assure la navigation et les graphiques Plotly. config.json contient les chemins du projet, le format CSV, la durée et le seuil.
- src/importation.py vérifie le CSV. src/nettoyage.py déduplique les lignes. src/sentiment.py gère les lexiques et le score. src/tendances.py calcule les fréquences. src/bilan.py assemble les traitements, filtres et exports.
- Les données sont synthétiques. Les formulations répétées peuvent influencer les fréquences. L’analyse lexicale ne comprend pas le sarcasme et certaines négations complexes. Les expressions rares peuvent déclencher une alerte. Une journée absente de la source ne permet pas une comparaison complète.

## Technologies et démonstration

Python exécute les traitements. Streamlit fournit l’interface, le module csv lit les fichiers, Plotly produit les graphiques interactifs et pytest exécute les tests. L’équipe utilise Git et GitHub pour suivre les contributions.

Le montage SocialPulse_Demo.mp4 présente six vues annotées. Les captures sont extraites de cette vidéo.

1. [Vue d’ensemble et sentiments](captures/vue-01.png)
2. [Comparaison des fréquences](captures/vue-02.png)
3. [Filtre sur « robotique »](captures/vue-03.png)
4. [Publications filtrées et option d’export](captures/vue-04.png)
5. [Rapport hebdomadaire](captures/vue-05.png)
6. [Rejets sur le jeu de démonstration](captures/vue-06.png)

Consulter le [tableau des scénarios](tests/resultats.csv), le [bilan](resultats_projet/bilan.csv), les [publications analysées](resultats_projet/publications.csv) et le [rapport](resultats_projet/rapport.txt).
