
# SocialPulse

## 1. Présentation du projet

SocialPulse est une plateforme développée en Python dans le cadre d'un projet académique à l'ENSET Mohammedia.

Elle a pour objectif de surveiller et d'analyser des publications issues des réseaux sociaux afin d'identifier les sentiments exprimés et de faciliter l'observation des tendances.

L'application utilise une interface Streamlit et des modules Python pour l'importation, la validation, le nettoyage et l'analyse des publications.

## 2. Équipe

- Sofia Hassani Idrissi
- Rim Matroufi

## 3. Fonctionnalités

### Fonctionnalités implémentées

- Importation des publications depuis un fichier CSV.
- Vérification de la structure du fichier et des données.
- Validation des identifiants, des dates et des textes.
- Détection des lignes invalides avec indication du motif de rejet.
- Suppression des publications ayant des identifiants en double.
- Exportation des rejets dans un fichier CSV.
- Chargement de deux lexiques modifiables : positif et négatif.
- Calcul du score de sentiment de chaque publication.
- Classification des publications en trois catégories : positif, négatif et neutre.
- Prise en compte de la négation avec les mots « pas » et « jamais ».

### Fonctionnalités prévues ou en cours de développement

- Tableau de bord interactif.
- Filtrage des publications par date et mot-clé.
- Détection des tendances émergentes.
- Visualisations graphiques interactives.
- Génération de rapports hebdomadaires.
- Exportation des résultats d'analyse.

## 4. Technologies utilisées

- Python
- Streamlit
- Pandas
- Plotly
- Pytest
- Git et GitHub

## 5. Architecture du projet

```text
SocialPulse/
│
├── app.py
├── config.json
├── requirements.txt
├── README.md
│
├── data/
│   ├── publications.csv
│   ├── positifs.txt
│   └── negatifs.txt
│
├── src/
│   ├── __init__.py
│   ├── importation.py
│   ├── nettoyage.py
│   └── sentiment.py
│
├── tests/
│
└── exports/
```

### Description des fichiers

- `app.py` : point d'entrée de l'application Streamlit.
- `config.json` : paramètres de configuration.
- `requirements.txt` : dépendances Python.
- `src/importation.py` : importation et validation des publications CSV.
- `src/nettoyage.py` : suppression des doublons et journalisation des rejets.
- `src/sentiment.py` : chargement des lexiques et analyse des sentiments.
- `data/publications.csv` : publications utilisées pour les analyses.
- `data/positifs.txt` : lexique des mots positifs.
- `data/negatifs.txt` : lexique des mots négatifs.
- `exports/` : fichiers de résultats exportés.
- `tests/` : tests du projet.

## 6. Format du fichier CSV

Le fichier des publications doit respecter le format suivant :

| Colonne | Description |
|---|---|
| `id` | Identifiant de la publication |
| `date` | Date au format AAAA-MM-JJ |
| `texte` | Contenu de la publication |

Exemple :

```csv
id,date,texte
P001,2026-12-01,Service excellent et rapide
P002,2026-12-02,Expérience décevante
P003,2026-12-03,Service correct
```

Le fichier doit être encodé en UTF-8 et utiliser la virgule comme séparateur.

## 7. Installation sous Windows

### Prérequis

- Python installé.
- Git installé.
- Une connexion Internet pour installer les dépendances.

### Étape 1 : Cloner le dépôt

```powershell
git clone https://github.com/Sofi190820/SocialPulse.git
cd SocialPulse
```

### Étape 2 : Créer un environnement virtuel

```powershell
python -m venv .venv
```

### Étape 3 : Installer les dépendances

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Étape 4 : Lancer l'application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

L'application s'ouvre dans le navigateur.

## 8. Exécution des modules

Depuis le dossier principal du projet :

### Importation et validation

```powershell
python src/importation.py
```

### Nettoyage des publications

```powershell
python src/nettoyage.py
```

### Analyse des sentiments

```powershell
python src/sentiment.py
```

## 9. Principe de l'analyse des sentiments

L'analyse repose sur deux lexiques :

- Le lexique positif attribue un score de `+1` à chaque mot positif reconnu.
- Le lexique négatif attribue un score de `-1` à chaque mot négatif reconnu.

La somme des scores détermine la classification :

| Score final | Classification |
|---|---|
| Supérieur à 0 | Positif |
| Inférieur à 0 | Négatif |
| Égal à 0 | Neutre |

La négation est également prise en compte pour inverser la polarité du prochain mot reconnu dans le lexique.

Exemples :

- « pas satisfait » : score négatif.
- « pas mauvais » : score positif.
- « jamais content » : score négatif.

## 10. Configuration

Les paramètres sont définis dans `config.json`.

| Paramètre | Valeur initiale |
|---|---|
| Seuil de détection des tendances | 50 % |
| Durée d'une période d'analyse | 7 jours |
| Encodage CSV | UTF-8 |
| Séparateur CSV | Virgule |

## 11. Limites du projet

L'analyse des sentiments repose sur une approche lexicale simple. Elle ne comprend pas encore toutes les subtilités du langage naturel, comme le sarcasme, les expressions complexes ou le contexte.

La gestion de la négation est limitée aux mots « pas » et « jamais ».

Les fonctionnalités de visualisation, de détection des tendances et de génération des rapports restent à intégrer dans l'application.

## 12. État du projet

Projet en cours de développement.
