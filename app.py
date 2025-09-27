import streamlit as st
import pandas as pd
from collections import defaultdict
import os
from datetime import datetime

# --- CONFIGURATION ---
MASTER_DATABASE_FILE = 'master_database.csv'
LEAGUES = { # Votre liste de logos
    "Premier League": {"logo_url": "https://www.thesportsdb.com/images/media/league/badge/f2rqw41588274889.png"},
    "Ligue 1": {"logo_url": "https://www.thesportsdb.com/images/media/league/badge/8tat2m1599332491.png"},
    "La Liga": {"logo_url": "https://www.thesportsdb.com/images/media/league/badge/7onmyv1599332418.png"},
    "Serie A": {"logo_url": "https://www.thesportsdb.com/images/media/league/badge/qcn51x1599332247.png"},
    # ... etc. pour toutes les autres ligues
}

# --- INTERFACE STREAMLIT ---
st.set_page_config(page_title="Tableau de Bord de l'Analyste", page_icon="📈", layout="wide")
st.title('📈 Tableau de Bord de l\'Analyste')

if not os.path.exists(MASTER_DATABASE_FILE):
    st.warning(f"La base de données maître `{MASTER_DATABASE_FILE}` n'a pas été trouvée. Veuillez d'abord lancer `mise_a_jour_complete.py`.")
else:
    @st.cache_data
    def charger_donnees():
        df = pd.read_csv(MASTER_DATABASE_FILE)
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        return df

    df = charger_donnees()
    st.caption(f"Dernière mise à jour : {pd.to_datetime(os.path.getmtime(MASTER_DATABASE_FILE), unit='s').strftime('%d/%m/%Y %H:%M:%S')}")

    aujourdhui = pd.to_datetime('today').normalize()
    df_avenir = df[df['Date'] >= aujourdhui].copy()
    df_passes = df[df['Date'] < aujourdhui].copy()
    
    df_avenir.sort_values(by='Date', inplace=True)

    # --- BARRE LATÉRALE ---
    st.sidebar.title("Navigation")
    if 'selection_ligue' not in st.session_state: st.session_state.selection_ligue = "Vue d'ensemble"
    if st.sidebar.button("Vue d'ensemble"): st.session_state.selection_ligue = "Vue d'ensemble"
    st.sidebar.markdown("---")
    
    matchs_par_ligue = defaultdict(list)
    for match in df_avenir.to_dict('records'):
        matchs_par_ligue[match['Ligue']].append(match)
    
    for ligue in sorted(matchs_par_ligue.keys()):
        if st.sidebar.button(ligue, use_container_width=True, key=ligue):
            st.session_state.selection_ligue = ligue

    # --- AFFICHAGE PRINCIPAL ---
    st.header("📅 Matchs à Venir")
    selection = st.session_state.selection_ligue
    
    matchs_a_afficher = df_avenir.to_dict('records') if selection == "Vue d'ensemble" else matchs_par_ligue.get(selection, [])

    if not matchs_a_afficher:
        st.info("Aucun match à venir pour cette sélection.")
    else:
        st.subheader("Vue d'ensemble" if selection == "Vue d'ensemble" else f"Matchs pour : {selection}")
        
        for match_data in matchs_a_afficher:
            titre = f"**{match_data['HomeTeam']}** vs **{match_data['AwayTeam']}** ({match_data['Ligue']} - {pd.to_datetime(match_data['Date']).strftime('%d/%m')})"
            
            with st.expander(titre):
                if pd.notna(match_data.get('Pred_H')):
                    probabilites = {'H': match_data['Pred_H'], 'D': match_data['Pred_D'], 'A': match_data['Pred_A']}
                    vainqueur_predit = max(probabilites, key=probabilites.get)
                    if vainqueur_predit == 'H': st.success(f"🏆 Vainqueur Prédit : {match_data['HomeTeam']} ({probabilites['H']:.1%})")
                    elif vainqueur_predit == 'A': st.success(f"🏆 Vainqueur Prédit : {match_data['AwayTeam']} ({probabilites['A']:.1%})")
                    else: st.info(f"🔎 Prédiction : Match Nul ({probabilites['D']:.1%})")
                else:
                    st.warning("Prédiction non disponible (manque de données historiques ou de cotes).")

                # Le reste de l'affichage...
                
    st.header("📜 Historique des Matchs Passés")
    st.dataframe(df_passes.sort_values(by='Date', ascending=False))