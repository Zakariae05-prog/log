from datetime import datetime
import os
import pandas as pd
import plotly.express as px
import streamlit as st

# Configuration de la page
st.set_page_config(
    page_title="Suivi des Améliorations - Ligne Câblage",
    page_icon="📊",
    layout="wide",
)

# Fichier de stockage local des données
DATA_FILE = "suivi_ameliorations_data.csv"


# Fonction pour charger les données
@st.cache_data
def load_data():
  if os.path.exists(DATA_FILE):
    return pd.read_csv(DATA_FILE)
  else:
    # Données initiales par défaut (exemple)
    df_init = pd.DataFrame(
        columns=[
            "Date",
            "Cycle_Time_sec",
            "Takt_Time_sec",
            "Scrap_Rate_pct",
            "Komax_Changeover_min",
            "Milk_Run_Active",
        ]
    )
    return df_init


df = load_data()

# Titre principal
st.title("🚀 Tableau de Bord - Suivi Post-Implémentation")
st.markdown(
    "Contrôle journalier des gains : **Temps de cycle**, **Taux de rebut**,"
    " **SMED Komax 550T** et **Milk-Run**."
)
st.markdown("---")

# --- SIDEBAR : SAISIE DES DONNÉES JOURNALIERES ---
st.sidebar.header("📝 Saisie Journalière")

with st.sidebar.form("saisie_form"):
  date_saisie = st.date_input("Date du jour", datetime.today())
  cycle_time = st.number_input(
      "Temps de cycle (poste assemblage/insertion) [s]",
      min_value=0.0,
      value=42.0,
      step=0.5,
  )
  takt_time = st.number_input(
      "Takt Time cible [s]", min_value=0.0, value=48.0, step=0.5
  )
  scrap_rate = st.number_input(
      "Taux de rebut [%]", min_value=0.0, max_value=100.0, value=1.2, step=0.1
  )
  komax_changeover = st.number_input(
      "Temps changement de série Komax 550T [min]",
      min_value=0.0,
      value=3.31,
      step=0.05,
  )
  milk_run = st.selectbox(
      "Implémentation Milk-Run / Déplacements 0%",
      ["Validé (100% sans dépla. inutiles)", "À surveiller"],
  )

  submit_button = st.form_submit_button(label="Enregistrer les données")

if submit_button:
  new_data = pd.DataFrame({
      "Date": [str(date_saisie)],
      "Cycle_Time_sec": [cycle_time],
      "Takt_Time_sec": [takt_time],
      "Scrap_Rate_pct": [scrap_rate],
      "Komax_Changeover_min": [komax_changeover],
      "Milk_Run_Active": [milk_run],
  })

  # Éviter les doublons pour la même date en écrasant ou concaténant
  if not df.empty and str(date_saisie) in df["Date"].values:
    df = df[df["Date"] != str(date_saisie)]

  df = pd.concat([df, new_data], ignore_index=True)
  df.to_csv(DATA_FILE, index=False)
  st.sidebar.success("Données enregistrées avec succès !")
  st.rerun()

# --- SECTION PRINCIPALE : INDICATEURS CLÉS (KPIs) ---
if not df.empty:
  df["Date"] = pd.to_datetime(df["Date"])
  df = df.sort_values("Date")
  dernier_jour = df.iloc[-1]

  col1, col2, col3, col4 = st.columns(4)

  with col1:
    delta_ct = dernier_jour["Cycle_Time_sec"] - dernier_jour["Takt_Time_sec"]
    st.metric(
        label="⏱️ Temps de Cycle vs Takt",
        value=f"{dernier_jour['Cycle_Time_sec']} s",
        delta=f"{delta_ct:.1f} s (Takt: {dernier_jour['Takt_Time_sec']}s)",
        delta_color="inverse",
    )

  with col2:
    st.metric(
        label="📉 Taux de Rebut",
        value=f"{dernier_jour['Scrap_Rate_pct']} %",
        delta="Objectif réduit",
        delta_color="normal",
    )

  with col3:
    st.metric(
        label="⚡ SMED Komax 550T",
        value=f"{dernier_jour['Komax_Changeover_min']} min",
        delta="Base initiale: 6.33 min",
        delta_color="inverse",
    )

  with col4:
    st.metric(
        label="🔄 Milk-Run / Déplacements",
        value=dernier_jour["Milk_Run_Active"],
        delta="100% Éliminé",
    )

  st.markdown("---")

  # --- GRAPHIQUES DE SUIVI ---
  st.subheader("📈 Évolution des Performances dans le Temps")

  tab1, tab2, tab3 = st.tabs(
      ["Temps de Cycle & Takt Time", "Taux de Rebut", "Changement de Série SMED"]
  )

  with tab1:
    fig_ct = px.line(
        df,
        x="Date",
        y=["Cycle_Time_sec", "Takt_Time_sec"],
        markers=True,
        title="Suivi du Temps de Cycle par rapport au Takt Time",
        labels={"value": "Secondes", "variable": "Indicateur"},
    )
    st.plotly_chart(fig_ct, use_container_width=True)

  with tab2:
    fig_scrap = px.bar(
        df,
        x="Date",
        y="Scrap_Rate_pct",
        title="Suivi Journalier du Taux de Rebut (%)",
        text="Scrap_Rate_pct",
    )
    fig_scrap.update_traces(texttemplate="%{text}%", textposition="outside")
    st.plotly_chart(fig_scrap, use_container_width=True)

  with tab3:
    fig_smed = px.line(
        df,
        x="Date",
        y="Komax_Changeover_min",
        markers=True,
        title="Évolution du Temps de Changement de Série (Komax 550T)",
        labels={"Komax_Changeover_min": "Minutes"},
    )
    # Ligne horizontale montrant l'ancienne référence
    fig_smed.add_hline(
        y=6.33,
        line_dash="dash",
        line_color="red",
        annotation_text="Ancienne référence (6.33 min)",
        annotation_position="bottom right",
    )
    fig_smed.add_hline(
        y=3.31,
        line_dash="dot",
        line_color="green",
        annotation_text="Nouvelle cible atteinte (3.31 min)",
        annotation_position="top right",
    )
    st.plotly_chart(fig_smed, use_container_width=True)

  # --- TABLEAU ET EXPORT DES DONNÉES ---
  st.markdown("---")
  st.subheader("📋 Historique complet des données")
  st.dataframe(df, use_container_width=True)

  csv = df.to_csv(index=False).encode("utf-8")
  st.download_button(
      label="📥 Télécharger l'historique CSV",
      data=csv,
      file_name="suivi_ameliorations_ligne.csv",
      mime="text/csv",
  )
else:
  st.info(
      "Veuillez entrer les premières données via le panneau latéral pour"
      " afficher le tableau de bord."
  )
