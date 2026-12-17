# SocialPulse

## Présentation du projet

SocialPulse est une application Python destinée à l'analyse
des publications des réseaux sociaux.

Elle permettra d'identifier les sentiments exprimés,
de détecter les tendances émergentes et de visualiser
les résultats à travers un tableau de bord interactif.

## Équipe

- Sofia Hassani Idrissi
- Rim

## Fonctionnalités prévues

- Importation et validation des publications CSV
- Nettoyage des données et suppression des doublons
- Analyse des sentiments positifs, négatifs et neutres
- Gestion de la négation
- Détection des tendances émergentes
- Filtrage par date et par mot-clé
- Visualisations graphiques interactives
- Exportation des résultats au format CSV
- Génération de rapports hebdomadaires

## Technologies utilisées

- Python 3.13
- Streamlit
- Pandas
- Plotly
- Pytest
- Git et GitHub

## Architecture du projet

- app.py : point d'entrée de l'application
- src/ : modules de traitement et d'analyse
- data/ : publications et lexiques
- tests/ : tests automatisés
- exports/ : résultats générés
- config.json : paramètres de configuration
- requirements.txt : dépendances Python

## Installation sous Windows

### 1. Cloner le dépôt

```bash
git clone https://github.com/Sofi190820/SocialPulse.git
cd SocialPulse
```

### 2. Créer un environnement virtuel

```powershell
python -m venv .venv
```

### 3. Installer les dépendances

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4. Lancer l'application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Configuration

Les paramètres sont modifiables dans config.json.

- Seuil de détection des tendances : 50 %
- Durée de chaque période d'analyse : 7 jours
- Encodage des fichiers : UTF-8

## État du projet

Projet en cours de développement.
