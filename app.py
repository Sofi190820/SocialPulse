import streamlit as st
import json
from pathlib import Path

# Chargement de la configuration
BASE_DIR = Path(__file__).resolve().parent

with open(BASE_DIR / "config.json", "r", encoding="utf-8") as fichier:
    config = json.load(fichier)

# Configuration de l'application
st.set_page_config(
    page_title=config["application"]["name"],
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Barre latérale
st.sidebar.title("📊 SocialPulse")

st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Accueil",
        "📈 Tableau de bord",
        "😊 Analyse des sentiments",
        "🔥 Tendances",
        "📋 Publications",
        "📥 Rapports et exportations"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("SocialPulse — Version 1.0.0")
st.sidebar.caption("Sofia & Rim | ENSET Mohammedia")

# Page d'accueil
if page == "🏠 Accueil":

    st.title("📊 SocialPulse")

    st.subheader(
        "Plateforme d'analyse des publications des réseaux sociaux"
    )

    st.markdown("---")

    st.write(
        """
        SocialPulse est une application permettant d'analyser
        les publications des réseaux sociaux, d'identifier les
        sentiments exprimés et de détecter les tendances émergentes.
        """
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("📋 Gestion des publications")

    with col2:
        st.success("😊 Analyse des sentiments")

    with col3:
        st.warning("🔥 Détection des tendances")

    st.markdown("---")

    st.subheader("Paramètres d'analyse")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Seuil de tendance",
            f"{config['analysis']['trend_threshold_percent']} %"
        )

    with col2:
        st.metric(
            "Période d'analyse",
            f"{config['analysis']['period_days']} jours"
        )

    st.success("Application initialisée avec succès.")

# Autres pages
else:
    st.title(page)
    st.info("Cette fonctionnalité est en cours de développement.")