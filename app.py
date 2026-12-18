import csv
import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st
from src.bilan import analyser, bilan, exporter, filtrer, lexique, lire_csv, rapport

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="SocialPulse", page_icon="📊", layout="wide")
st.markdown("""
<style>
.block-container {padding-top:3.8rem; max-width:1450px}
[data-testid="stMetric"] {background:rgba(112,138,192,.06);border-radius:15px;
padding:14px 18px;border-top:3px solid #7189ff}
.st-key-positif [data-testid="stMetric"] {border-top-color:#14b89a}
.st-key-neutre [data-testid="stMetric"] {border-top-color:#91a3c2}
.st-key-negatif [data-testid="stMetric"] {border-top-color:#ef715f}
[data-testid="stMetricValue"] {font-variant-numeric:tabular-nums}
</style>
""", unsafe_allow_html=True)
st.sidebar.title("SocialPulse")
st.sidebar.caption("ENSET Mohammedia · Analyse des publications")
st.title("SocialPulse")
try:
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))
    chemins = cfg["paths"]
    analyse = cfg["analysis"]
    jours = analyse["period_days"]
    seuil = analyse["trend_threshold_percent"]
    if type(jours) is not int or not 1 <= jours <= 365 or not 0 <= seuil <= 100000:
        raise ValueError("Vérifiez la durée et le seuil dans config.json.")
    projet = [ROOT / chemins[k] for k in ("publications", "positive_lexicon", "negative_lexicon")]
    demo = [ROOT / "demo" / nom for nom in ("publications.csv", "positifs.txt", "negatifs.txt")]
    source = st.sidebar.radio("Source", ["Projet", "Démonstration", "Importer un CSV"],
                              index=0 if all(p.is_file() for p in projet) else 1)
    donnees, pos, neg = projet if source == "Projet" else demo
    if source == "Importer un CSV":
        fichier = st.sidebar.file_uploader("CSV UTF-8 • id,date,texte", type="csv")
        if not fichier:
            st.info("Sélectionne un fichier CSV dans le menu de gauche.")
            st.stop()
        if st.sidebar.checkbox("Utiliser les lexiques du projet"):
            pos, neg = projet[1:]
        contenu = fichier.getvalue()
    else:
        contenu = donnees.read_bytes()
    lignes, rejets = lire_csv(contenu)
    moteur = None
    if source == "Projet" and (ROOT / "src/sentiment.py").is_file():
        from src import sentiment as moteur
    lignes = analyser(lignes, lexique(pos), lexique(neg), moteur)
except (OSError, csv.Error, ValueError, KeyError, TypeError, ImportError) as exc:
    st.error(f"Chargement impossible. Vérifie la source et les fichiers. {exc}")
    st.stop()

st.sidebar.caption("Lexiques du projet" if pos == projet[1] else "Lexiques de démonstration")
st.sidebar.caption("Analyse • " + ("src/sentiment.py" if moteur else "lexiques locaux"))
st.sidebar.caption("Sofia Hassani Idrissi · Rim Matroufi")
if source == "Démonstration":
    st.caption("DÉMONSTRATION  /  Données fictives")
with st.expander(f"Qualité des données  ·  {len(lignes)} retenues  /  {len(rejets)} rejetées"):
    if rejets:
        st.dataframe(rejets, hide_index=True)
        st.download_button("Télécharger les rejets", exporter(rejets), "rejets.csv", "text/csv")
    else:
        st.write("Aucun rejet.")
if not lignes:
    st.warning("Aucune publication valide.")
    st.stop()

dates = sorted({date.fromisoformat(p["date"]) for p in lignes})
if len(lignes) < 150 or len(dates) < 14:
    st.warning("Échantillon réduit. La validation finale exige 150 publications sur au moins 14 jours.")
periode = st.sidebar.date_input("Dates incluses", (dates[0], dates[-1]),
                                min_value=dates[0], max_value=dates[-1], format="DD/MM/YYYY")
mot = st.sidebar.text_input("Rechercher dans le texte", placeholder="Ex. robotique").strip()
seuil = st.sidebar.number_input("Seuil de hausse (%)", min_value=0.0, value=float(seuil))
if len(periode) != 2:
    st.info("Choisis aussi la date de fin.")
    st.stop()
debut, fin = periode
selection = filtrer(lignes, debut.isoformat(), fin.isoformat(), mot)
if not selection:
    st.info("Aucun résultat. Modifie les dates ou le mot-clé.")
    st.stop()
st.markdown(f"**Du {debut:%d/%m/%Y} au {fin:%d/%m/%Y}**")
compte = Counter(p["sentiment"] for p in selection)
categories = ["positif", "neutre", "négatif"]
couleurs = ["#14B89A", "#91A3C2", "#EF715F"]
colonnes = st.columns(4)
colonnes[0].metric("Publications", len(selection), border=True)
for col, cat in zip(colonnes[1:], categories):
    part = f"{100*compte[cat]/len(selection):.1f}".replace(".", ",")
    with col.container(key=cat.replace("é", "e")):
        st.metric(f"{cat.capitalize()} · {part} %", compte[cat], border=True)

vue, tendances, textes, mail = st.tabs(["Vue d’ensemble", "Tendances", "Publications", "Rapport hebdomadaire"])
duree = (fin - debut).days + 1
with vue:
    calendrier = [d for d in dates if debut <= d <= fin]
    if len(calendrier) < duree:
        st.caption("Seuls les jours présents dans le fichier source sont représentés.")
    volumes = Counter((p["date"], p["sentiment"]) for p in selection)
    gauche, droite = st.columns([3, 2])
    mois = "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split()
    libelles = [f"{d.day} {mois[d.month-1]}" + (f" {d.year}" if debut.year != fin.year else "") for d in calendrier]
    style = dict(height=325, margin=dict(t=15,b=20,l=10,r=10),
                 legend=dict(orientation="h", x=.5, xanchor="center", y=-.24))
    with gauche.container(border=True):
        st.markdown("**Publications par jour**")
        pourcent = st.toggle("Afficher en pourcentage")
        fig = go.Figure()
        for cat, couleur in zip(categories, couleurs):
            valeurs = [volumes[d.isoformat(),cat] for d in calendrier]
            fig.add_bar(name=cat.capitalize(), x=libelles, y=valeurs, marker_color=couleur,
                        customdata=valeurs, hovertemplate="%{x} · %{customdata} publication(s)<extra>"+cat+"</extra>")
        fig.update_layout(**style, barmode="stack", bargap=.32, barnorm="percent" if pourcent else "")
        fig.update_yaxes(title="Part (%)" if pourcent else "Publications (nombre)", rangemode="tozero")
        fig.update_xaxes(type="category", tickmode="array", tickvals=libelles[::max(1,(len(libelles)+6)//7)])
        st.plotly_chart(fig, width="stretch", config={"displayModeBar":False})
    with droite.container(border=True):
        st.markdown("**Sentiments (%)**")
        st.caption("Part de chaque sentiment dans la sélection")
        anneau = go.Figure(go.Pie(labels=[c.capitalize() for c in categories],
            values=[compte[c] for c in categories], hole=.64, marker_colors=couleurs,
            textinfo="percent", sort=False, hovertemplate="%{label} · %{value} (%{percent})<extra></extra>"))
        anneau.update_layout(**style, annotations=[dict(text=f"<b>{len(selection)}</b>",showarrow=False,font_size=26)])
        st.plotly_chart(anneau, width="stretch", config={"displayModeBar":False})
    st.caption("Chaque mot du lexique vaut +1 ou −1. « Pas » et « jamais » inversent le prochain mot reconnu. Le sarcasme peut fausser le score.")
def couverture(n):
    return sum(fin - timedelta(days=2*n-1) <= d <= fin for d in dates) == 2*n


with tendances:
    if duree < 2*jours or not couverture(jours):
        st.info(f"Sélectionne deux périodes complètes de {jours} jours consécutifs.")
    else:
        _, _, stats = bilan(selection, fin.isoformat(), jours, seuil)
        st.caption(f"Comparaison des {2*jours} derniers jours sélectionnés. Un mot compte une fois par publication. Une hausse doit dépasser {seuil:g} %. Une base nulle donne « nouveau » sans pourcentage.")
        if stats:
            r = stats[0]
            st.write(f"P1 · {r['debut_1']} — {r['fin_1']}   /   P2 · {r['debut_2']} — {r['fin_2']}")
            meilleurs = [item for item in stats if item["alerte"]][:3]
            if meilleurs:
                st.markdown("**Mots en hausse ou nouveaux**")
                for col, item in zip(st.columns(len(meilleurs)), meilleurs):
                    with col.container(border=True):
                        st.write(item["mot"].capitalize())
                        variation = "Nouveau" if item["statut"] == "nouveau" else f"+{item['evolution_pct']:.1f} %"
                        st.write(f"{item['frequence_1']} → {item['frequence_2']} publications · {variation}")
            alertes = st.checkbox("Afficher seulement les alertes")
            visibles = [r for r in stats if not alertes or r["alerte"]]
            if visibles:
                st.dataframe([{"Mot": r["mot"], "P1": r["frequence_1"], "P2": r["frequence_2"],
                    "Évolution (%)": round(r["evolution_pct"], 2) if r["evolution_pct"] is not None else None,
                    "Statut": r["statut"]} for r in visibles], hide_index=True)
                st.download_button("Exporter le bilan affiché", exporter(visibles), "bilan.csv", "text/csv")
            else:
                st.info("Aucune alerte.")
        else:
            st.info("Aucun mot-clé exploitable.")
with textes:
    st.dataframe(selection, hide_index=True)
    st.download_button("Exporter la sélection", exporter(selection), "selection.csv", "text/csv")
with mail:
    if duree >= 14 and couverture(7):
        message = rapport(selection, fin.isoformat(), seuil, mot)
        st.caption("Brouillon local sur les 14 derniers jours sélectionnés. Aucun envoi automatique.")
        st.code(message, language=None)
        st.download_button("Télécharger le message", message, "rapport.txt", "text/plain")
    else:
        st.info("Le rapport nécessite 14 jours consécutifs couverts par la sélection.")
