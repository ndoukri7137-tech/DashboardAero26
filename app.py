# ============================================================
#  DashboardAero26 : dashboard aéronautique avec Streamlit
#  Lancement : streamlit run app.py
# ============================================================

# --- Identifiants de connexion (modifiables ici) ---
USERNAME = "DOUKRI NAJOUA"
PASSWORD = "123456789"

# --- Bibliothèques ---
import math                      # bibliothèque standard de Python
from pathlib import Path         # bibliothèque standard de Python

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from streamlit import config

# Doit être la première commande d'affichage Streamlit
st.set_page_config(page_title="DashboardAero26", page_icon="✈️", layout="wide")

# ------------------------------------------------------------
# Constantes : couleurs, fichier, coordonnées des aéroports
# ------------------------------------------------------------
NUIT, CIEL, ORANGE = "#0b1f3a", "#38bdf8", "#f97316"
BLEU_GRAPH, ORANGE_GRAPH = "#2a78d6", "#eb6834"
# Palette vérifiée pour rester lisible (une couleur fixe par catégorie)
PALETTE = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]
SYMBOLES = ["circle", "square", "diamond", "cross", "triangle-up", "x"]

# Chemin relatif au fichier app.py (fonctionne en local et sur le Cloud)
FICHIER_CSV = Path(__file__).parent / "flights_aero.csv"

# Code : (latitude, longitude, position de l'étiquette sur la carte)
AEROPORTS = {
    "CMN": (33.3675, -7.5897, "middle left"),
    "RAK": (31.6069, -8.0363, "middle right"),
    "TNG": (35.7269, -5.9169, "top center"),
    "AGA": (30.3250, -9.4131, "bottom center"),
    "ORY": (48.7233, 2.3794, "top center"),
    "MAD": (40.4722, -3.5608, "top center"),
    "LHR": (51.4700, -0.4543, "top center"),
    "IST": (41.2603, 28.7420, "top center"),
}

COLONNES_NUM = {
    "distance_km": "Distance", "duration_min": "Durée", "delay_min": "Retard",
    "cruise_altitude_ft": "Altitude", "cruise_speed_kts": "Vitesse",
    "fuel_burn_kg": "Carburant", "co2_kg": "CO₂",
    "load_factor": "Load factor", "passengers": "Passagers",
}


# ------------------------------------------------------------
# Thème clair forcé (sans dossier .streamlit)
# Évite un texte illisible si l'ordinateur est en mode sombre
# ------------------------------------------------------------
def appliquer_theme():
    theme = {
        "theme.base": "light",
        "theme.primaryColor": ORANGE,
        "theme.backgroundColor": "#f3f7fc",
        "theme.secondaryBackgroundColor": "#ffffff",
        "theme.textColor": NUIT,
    }
    if any(config.get_option(cle) != valeur for cle, valeur in theme.items()):
        for cle, valeur in theme.items():
            config.set_option(cle, valeur)
        st.rerun()  # on relance une fois pour que le thème soit pris en compte


# ------------------------------------------------------------
# Style CSS commun
# ------------------------------------------------------------
def style_css():
    st.markdown(f"""
    <style>
    .block-container {{ padding-top: 3.5rem; }}
    header[data-testid="stHeader"] {{ background: transparent; }}

    /* Barre latérale bleu nuit */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {NUIT} 0%, #133b6b 100%);
    }}
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label p,
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
        color: #ffffff !important;
    }}
    section[data-testid="stSidebar"] button[kind="secondary"] {{
        background: {ORANGE}; border: none; color: #ffffff; font-weight: 700;
    }}

    /* Bandeau de titre */
    .bandeau {{
        background: linear-gradient(120deg, {NUIT} 0%, #1d4e89 65%, {CIEL} 100%);
        border-bottom: 5px solid {ORANGE};
        border-radius: 18px; padding: 22px 30px; margin-bottom: 18px;
        box-shadow: 0 10px 25px rgba(11,31,58,.25);
    }}
    .bandeau h1 {{ color: #fff; margin: 0; padding: 0; font-size: 2rem; }}
    .bandeau p {{ color: #dbeafe; margin: 6px 0 0 0; }}

    /* Cartes KPI */
    .grille-kpi {{
        display: grid; grid-template-columns: repeat(6, 1fr);
        gap: 14px; margin-bottom: 18px;
    }}
    @media (max-width: 1200px) {{ .grille-kpi {{ grid-template-columns: repeat(3, 1fr); }} }}
    @media (max-width: 640px)  {{ .grille-kpi {{ grid-template-columns: repeat(2, 1fr); }} }}
    .carte {{
        border-radius: 16px; padding: 16px; color: #fff;
        box-shadow: 0 8px 20px rgba(11,31,58,.22);
        border-top: 4px solid {ORANGE};
    }}
    .carte .icone {{ font-size: 1.4rem; }}
    .carte .titre {{ font-size: .82rem; color: #e0f2fe; margin-top: 4px; }}
    .carte .valeur {{ font-size: 1.55rem; font-weight: 800; white-space: nowrap; }}

    /* Onglets et graphiques */
    button[data-baseweb="tab"] p, button[data-testid="stTab"] p {{ font-weight: 700; }}
    div[data-testid="stPlotlyChart"] {{
        background: #fff; border-radius: 14px; overflow: hidden;
        box-shadow: 0 4px 14px rgba(11,31,58,.09);
    }}
    </style>
    """, unsafe_allow_html=True)


# ------------------------------------------------------------
# 1) Page de connexion
# ------------------------------------------------------------
def page_connexion():
    # Style propre à la page de connexion
    st.markdown(f"""
    <style>
    .stApp {{ background: linear-gradient(160deg, {NUIT} 0%, #1d4e89 60%, {CIEL} 100%); }}
    div[data-testid="stForm"] {{
        background: #fff; border-radius: 20px; padding: 30px;
        border-top: 6px solid {ORANGE};
        box-shadow: 0 20px 50px rgba(0,0,0,.35);
    }}
    .titre-login {{ text-align: center; color: #fff; margin-top: 8vh; }}
    .titre-login .avion {{ font-size: 3.5rem; }}
    .titre-login h1 {{ color: #fff; }}
    </style>
    <div class="titre-login">
        <div class="avion">✈️</div>
        <h1>DashboardAero26</h1>
        <p>Connectez-vous pour accéder au tableau de bord</p>
    </div>
    """, unsafe_allow_html=True)

    _, centre, _ = st.columns([1, 1.2, 1])
    with centre:
        # Un formulaire permet aussi de valider avec la touche Entrée
        with st.form("connexion"):
            utilisateur = st.text_input("Nom d'utilisateur")
            mot_de_passe = st.text_input("Mot de passe", type="password")
            valider = st.form_submit_button("Se connecter", type="primary", width="stretch")

        if valider:
            if utilisateur.strip() == USERNAME and mot_de_passe == PASSWORD:
                st.session_state["connecte"] = True
                st.rerun()
            else:
                st.error("Nom d'utilisateur ou mot de passe incorrect.")


def se_deconnecter():
    st.session_state["connecte"] = False


# ------------------------------------------------------------
# 2) Chargement des données (mis en cache)
# ------------------------------------------------------------
@st.cache_data
def charger_donnees():
    df = pd.read_csv(FICHIER_CSV)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["route"] = df["origin"].astype(str) + " → " + df["destination"].astype(str)
    return df


# ------------------------------------------------------------
# 3) Filtres de la barre latérale
# ------------------------------------------------------------
def filtrer(df):
    with st.sidebar:
        st.markdown("## ✈️ Filtres")

        date_min, date_max = df["date"].min().date(), df["date"].max().date()
        periode = st.date_input(
            "Période", value=(date_min, date_max),
            min_value=date_min, max_value=date_max, format="DD/MM/YYYY",
        )
        compagnies = st.multiselect("Compagnies", sorted(df["airline"].unique()), placeholder="Toutes")
        avions = st.multiselect("Types d'avion", sorted(df["aircraft_type"].unique()), placeholder="Tous")
        departs = st.multiselect("Aéroports de départ", sorted(df["origin"].unique()), placeholder="Tous")
        st.caption("Une liste vide signifie « tout afficher ».")
        st.divider()
        st.button("Se déconnecter", on_click=se_deconnecter, width="stretch")

    # Pendant la sélection, Streamlit peut ne renvoyer qu'une seule date
    debut = periode[0] if len(periode) > 0 else date_min
    fin = periode[1] if len(periode) > 1 else date_max

    masque = df["date"].between(pd.Timestamp(debut), pd.Timestamp(fin))
    if compagnies:
        masque &= df["airline"].isin(compagnies)
    if avions:
        masque &= df["aircraft_type"].isin(avions)
    if departs:
        masque &= df["origin"].isin(departs)
    return df[masque]


# ------------------------------------------------------------
# 4) Cartes KPI
# ------------------------------------------------------------
def nombre(valeur, decimales=0):
    """Format français : 12 345,6"""
    return f"{valeur:,.{decimales}f}".replace(",", " ").replace(".", ",")


def cartes_kpi(df):
    kpis = [
        ("🛫", "Nombre de vols", nombre(len(df))),
        ("⏱️", "Retard moyen", f"{nombre(df['delay_min'].mean(), 1)} min"),
        ("⛽", "Carburant moyen", f"{nombre(df['fuel_burn_kg'].mean())} kg"),
        ("🌍", "CO₂ total", f"{nombre(df['co2_kg'].sum() / 1000)} t"),
        ("📊", "Load factor moyen", f"{nombre(df['load_factor'].mean() * 100, 1)} %"),
        ("👥", "Passagers moyens", nombre(df["passengers"].mean())),
    ]
    fonds = [f"linear-gradient(135deg, {NUIT}, #1d4e89)",
             "linear-gradient(135deg, #1d4e89, #0284c7)"]
    html = "".join(
        f'<div class="carte" style="background:{fonds[i % 2]}">'
        f'<div class="icone">{icone}</div><div class="titre">{titre}</div>'
        f'<div class="valeur">{valeur}</div></div>'
        for i, (icone, titre, valeur) in enumerate(kpis)
    )
    st.markdown(f'<div class="grille-kpi">{html}</div>', unsafe_allow_html=True)


# ------------------------------------------------------------
# Fonctions utiles pour les graphiques
# ------------------------------------------------------------
def afficher(fig, titre, hauteur=420):
    """Applique le même style à tous les graphiques puis les affiche."""
    fig.update_layout(
        title=dict(text=titre, font=dict(size=17, color=NUIT)),
        height=hauteur, template="plotly_white", font=dict(color=NUIT),
        margin=dict(l=20, r=40, t=60, b=20),
        separators=", ",   # virgule décimale, espace pour les milliers
    )
    st.plotly_chart(fig, width="stretch", theme=None)


def couleurs_fixes(df_complet, colonne):
    """Chaque catégorie garde sa couleur, même après filtrage."""
    valeurs = sorted(df_complet[colonne].unique())
    return {v: PALETTE[i % len(PALETTE)] for i, v in enumerate(valeurs)}


# ------------------------------------------------------------
# Onglet 1 : Vue d'ensemble
# ------------------------------------------------------------
def onglet_vue_ensemble(df):
    # Retard moyen par jour + moyenne glissante sur 7 jours (plus lisible)
    jour = df.groupby("date")["delay_min"].mean().sort_index()
    glissante = jour.rolling("7D").mean()

    fig = go.Figure()
    fig.add_scatter(x=jour.index, y=jour.values, name="Retard moyen du jour",
                    mode="lines", line=dict(color=BLEU_GRAPH, width=1.5))
    fig.add_scatter(x=glissante.index, y=glissante.values, name="Moyenne sur 7 jours",
                    mode="lines", line=dict(color=ORANGE_GRAPH, width=3))
    fig.update_layout(hovermode="x unified", yaxis_title="Retard (min)",
                      legend=dict(orientation="h", y=1.02, x=1, xanchor="right", yanchor="bottom"))
    fig.update_xaxes(tickformat="%d/%m/%Y", hoverformat="%d/%m/%Y")
    fig.update_traces(hovertemplate="%{y:.1f} min")
    afficher(fig, "Évolution du retard moyen par jour")

    # Retard moyen par compagnie, de la plus en retard à la moins en retard
    moyenne = (df.groupby("airline", as_index=False)["delay_min"].mean()
                 .sort_values("delay_min", ascending=False))
    fig = px.bar(moyenne, x="airline", y="delay_min", text_auto=".1f",
                 color_discrete_sequence=[BLEU_GRAPH],
                 labels={"airline": "Compagnie", "delay_min": "Retard moyen (min)"})
    afficher(fig, "Retard moyen par compagnie")


# ------------------------------------------------------------
# Onglet 2 : Routes et compagnies
# ------------------------------------------------------------
def onglet_routes(df):
    gauche, droite = st.columns(2)
    with gauche:
        top = df["route"].value_counts().head(10).rename_axis("route").reset_index(name="vols")
        fig = px.bar(top, x="vols", y="route", orientation="h", text="vols",
                     color_discrete_sequence=[BLEU_GRAPH],
                     labels={"vols": "Nombre de vols", "route": "Route"})
        fig.update_yaxes(autorange="reversed")   # la première route en haut
        afficher(fig, "Top 10 des routes par nombre de vols", 460)
    with droite:
        fig = px.box(df, x="delay_min", y="airline", color_discrete_sequence=[BLEU_GRAPH],
                     labels={"delay_min": "Retard (min)", "airline": "Compagnie"})
        afficher(fig, "Distribution des retards par compagnie", 460)

    comptage = df["airline"].value_counts().rename_axis("airline").reset_index(name="vols")
    fig = px.bar(comptage, x="airline", y="vols", text="vols",
                 color_discrete_sequence=[BLEU_GRAPH],
                 labels={"airline": "Compagnie", "vols": "Nombre de vols"})
    afficher(fig, "Nombre de vols par compagnie", 360)


# ------------------------------------------------------------
# Onglet 3 : Flotte
# ------------------------------------------------------------
def courbe_densite(serie, largeur_classe):
    """Courbe lissée (équivalent du kde=True de Seaborn), sans autre bibliothèque."""
    ecart = serie.std()
    if len(serie) < 2 or not ecart > 0:
        return None, None
    h = 1.06 * ecart * len(serie) ** (-1 / 5)   # règle de Silverman
    mini, maxi = serie.min(), serie.max()
    x = [mini + (maxi - mini) * i / 200 for i in range(201)]
    facteur = largeur_classe / (h * math.sqrt(2 * math.pi))   # mise à l'échelle en nombre de vols
    y = [(math.e ** (-0.5 * ((point - serie) / h) ** 2)).sum() * facteur for point in x]
    return x, y


def onglet_flotte(df, couleurs_avions):
    gauche, droite = st.columns(2)
    with gauche:
        avions = df["aircraft_type"].value_counts().rename_axis("type").reset_index(name="vols")
        fig = px.pie(avions, names="type", values="vols", hole=0.5,
                     color="type", color_discrete_map=couleurs_avions)
        fig.update_traces(textinfo="label+percent", textposition="outside",
                          marker=dict(line=dict(color="#fff", width=2)))
        afficher(fig, "Répartition des vols par type d'avion", 450)
    with droite:
        retards = df["delay_min"]
        largeur = max((retards.max() - retards.min()) / 30, 1)   # environ 30 classes
        fig = go.Figure()
        fig.add_histogram(x=retards, name="Vols", marker=dict(color=BLEU_GRAPH, line=dict(color="#fff", width=1)),
                          xbins=dict(start=retards.min(), end=retards.max() + largeur, size=largeur))
        x, y = courbe_densite(retards, largeur)
        if x:
            fig.add_scatter(x=x, y=y, name="Tendance", line=dict(color=ORANGE_GRAPH, width=3), hoverinfo="skip")
        fig.update_layout(xaxis_title="Retard (min)", yaxis_title="Nombre de vols",
                          legend=dict(x=1, xanchor="right", y=1))
        afficher(fig, "Distribution des retards", 450)


# ------------------------------------------------------------
# Onglet 4 : Carburant et CO₂
# ------------------------------------------------------------
def onglet_carburant(df, couleurs_compagnies):
    st.caption("Astuce : cliquez sur une compagnie dans la légende pour la masquer, double-cliquez pour l'isoler.")
    symboles = {nom: SYMBOLES[i % 6] for i, nom in enumerate(couleurs_compagnies)}

    gauche, droite = st.columns(2)
    for zone, colonne, libelle in [(gauche, "fuel_burn_kg", "Carburant consommé (kg)"),
                                   (droite, "co2_kg", "CO₂ émis (kg)")]:
        with zone:
            fig = px.scatter(df, x="distance_km", y=colonne, color="airline", symbol="airline",
                             color_discrete_map=couleurs_compagnies, symbol_map=symboles,
                             opacity=0.75, hover_data=["flight_id", "route", "aircraft_type"],
                             labels={"distance_km": "Distance (km)", colonne: libelle,
                                     "airline": "Compagnie", "route": "Route",
                                     "flight_id": "Vol", "aircraft_type": "Avion"})
            fig.update_traces(marker_size=8)
            fig.update_layout(legend=dict(orientation="h", y=-0.2, title_text=""))
            afficher(fig, f"Distance et {'consommation de carburant' if colonne == 'fuel_burn_kg' else 'émissions de CO₂'}", 480)

    if len(df) < 2:
        st.info("Il faut au moins 2 vols pour calculer les corrélations.")
        return
    matrice = df[list(COLONNES_NUM)].corr().rename(index=COLONNES_NUM, columns=COLONNES_NUM)
    fig = px.imshow(matrice, text_auto=".2f", zmin=-1, zmax=1, aspect="auto",
                    color_continuous_scale=["#1f5fae", "#f0efec", "#c2410c"])
    fig.update_traces(xgap=2, ygap=2)
    afficher(fig, "Matrice de corrélation (de -1 à +1)", 560)


# ------------------------------------------------------------
# Onglet 5 : Carte
# ------------------------------------------------------------
def style_carte(fig):
    fig.update_geos(
        resolution=50, projection_type="mercator",
        lonaxis_range=[-14, 33], lataxis_range=[27, 55],
        showland=True, landcolor="#e8eef7", showocean=True, oceancolor="#cfe8fb",
        showcountries=True, countrycolor="#9fb3cc",
    )


def onglet_carte(df):
    # Flux orientés : origine -> destination
    flux = (df.groupby(["origin", "destination"]).size().reset_index(name="vols")
              .sort_values("vols", ascending=False))

    # Sur la carte, l'aller et le retour sont réunis sur une seule ligne
    paires = {}
    for _, ligne in flux.iterrows():
        cle = tuple(sorted([ligne["origin"], ligne["destination"]]))
        paires[cle] = paires.get(cle, 0) + ligne["vols"]
    maximum = max(paires.values())

    fig = go.Figure()
    for (a, b), total in paires.items():
        if a not in AEROPORTS or b not in AEROPORTS:
            continue
        (lat_a, lon_a, _), (lat_b, lon_b, _) = AEROPORTS[a], AEROPORTS[b]
        # Des points intermédiaires permettent le survol tout le long de la ligne
        etapes = [i / 20 for i in range(21)]
        fig.add_scattergeo(
            lat=[lat_a + (lat_b - lat_a) * t for t in etapes],
            lon=[lon_a + (lon_b - lon_a) * t for t in etapes],
            mode="lines", showlegend=False, opacity=0.55,
            line=dict(width=0.8 + total / maximum * 5, color=BLEU_GRAPH),
            text=f"{a} ⇄ {b} : {total} vols", hoverinfo="text",
        )

    trafic = df["origin"].value_counts().add(df["destination"].value_counts(), fill_value=0)
    codes = [c for c in AEROPORTS if c in trafic.index]
    fig.add_scattergeo(
        lat=[AEROPORTS[c][0] for c in codes], lon=[AEROPORTS[c][1] for c in codes],
        text=codes, textposition=[AEROPORTS[c][2] for c in codes], mode="markers+text",
        marker=dict(size=12, color=ORANGE, line=dict(width=2, color="#fff")),
        textfont=dict(size=13, color=NUIT), showlegend=False,
        customdata=[int(trafic[c]) for c in codes],
        hovertemplate="%{text} : %{customdata} départs + arrivées<extra></extra>",
    )
    style_carte(fig)
    afficher(fig, "Flux entre les principaux aéroports (épaisseur = nombre de vols)", 620)

    st.markdown("#### Top 10 des flux")
    st.dataframe(flux.head(10).rename(columns={"origin": "Origine", "destination": "Destination", "vols": "Vols"}),
                 hide_index=True, width="stretch")

    # Positions lat/lon enregistrées pour chaque vol
    positions = df.dropna(subset=["lat", "lon"])
    fig = go.Figure(go.Scattergeo(
        lat=positions["lat"], lon=positions["lon"], mode="markers",
        marker=dict(size=7, color=BLEU_GRAPH, opacity=0.55),
        text=positions["flight_id"] + " · " + positions["route"],
        hovertemplate="%{text}<extra></extra>",
    ))
    style_carte(fig)
    afficher(fig, "Positions géographiques des vols", 560)


# ------------------------------------------------------------
# Onglet 6 : Données
# ------------------------------------------------------------
def onglet_donnees(df):
    st.markdown(f"**{nombre(len(df))} vols** correspondent aux filtres.")
    st.dataframe(df, hide_index=True, width="stretch",
                 column_config={"date": st.column_config.DateColumn("date", format="DD/MM/YYYY")})

    # utf-8-sig : les accents et la flèche s'affichent bien dans Excel
    csv = df.to_csv(index=False, date_format="%Y-%m-%d").encode("utf-8-sig")
    st.download_button("⬇️ Télécharger les données filtrées (CSV)", csv,
                       file_name="vols_filtres.csv", mime="text/csv", type="primary")

    with st.expander("🔎 Exploration du jeu de données"):
        a, b, c, d = st.columns(4)
        a.metric("Colonnes", df.shape[1])
        b.metric("Compagnies", df["airline"].nunique())
        c.metric("Types d'avions", df["aircraft_type"].nunique())
        d.metric("Aéroports de départ", df["origin"].nunique())
        st.write(f"Période : du {df['date'].min():%d/%m/%Y} au {df['date'].max():%d/%m/%Y}")

        st.markdown("**Types de données et valeurs manquantes**")
        infos = pd.DataFrame({
            "Colonne": df.columns,
            "Type": df.dtypes.astype(str).values,
            "Valeurs non nulles": df.notna().sum().values,
            "Valeurs manquantes": df.isna().sum().values,
        })
        st.dataframe(infos, hide_index=True, width="stretch")

        st.markdown("**Statistiques descriptives**")
        st.dataframe(df.select_dtypes("number").describe().T, width="stretch")

        gauche, droite = st.columns(2)
        gauche.markdown("**Vols par compagnie**")
        gauche.dataframe(df["airline"].value_counts(), width="stretch")
        droite.markdown("**Vols par type d'avion**")
        droite.dataframe(df["aircraft_type"].value_counts(), width="stretch")


# ------------------------------------------------------------
# Programme principal
# ------------------------------------------------------------
def main():
    appliquer_theme()
    style_css()

    # Tant que l'utilisateur n'est pas connecté, on n'affiche rien d'autre
    if not st.session_state.get("connecte", False):
        page_connexion()
        st.stop()

    if not FICHIER_CSV.exists():
        st.error("Fichier flights_aero.csv introuvable : placez-le à côté de app.py.")
        st.stop()

    df_complet = charger_donnees()
    df = filtrer(df_complet)

    st.markdown(
        '<div class="bandeau"><h1>✈️ DashboardAero26</h1>'
        '<p>Analyse des vols : ponctualité, routes, flotte, carburant et CO₂</p></div>',
        unsafe_allow_html=True,
    )

    if df.empty:
        st.warning("Aucun vol ne correspond à ces filtres. Modifiez votre sélection.")
        st.stop()

    cartes_kpi(df)

    onglets = st.tabs(["📈 Vue d'ensemble", "🧭 Routes & compagnies", "🛩️ Flotte",
                       "⛽ Carburant & CO₂", "🗺️ Carte des flux", "📋 Données"])
    with onglets[0]:
        onglet_vue_ensemble(df)
    with onglets[1]:
        onglet_routes(df)
    with onglets[2]:
        onglet_flotte(df, couleurs_fixes(df_complet, "aircraft_type"))
    with onglets[3]:
        onglet_carburant(df, couleurs_fixes(df_complet, "airline"))
    with onglets[4]:
        onglet_carte(df)
    with onglets[5]:
        onglet_donnees(df)


main()
