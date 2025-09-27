import requests
import pandas as pd
import os
from datetime import datetime
import json
import time

# --- CONFIGURATION ---
LEAGUES = { "Premier League": {"id_db": "4328"}, "Ligue 1": {"id_db": "4334"}, "La Liga": {"id_db": "4335"}, "Serie A": {"id_db": "4332"}, "Bundesliga": {"id_db": "4331"} }
API_KEY_SPORTSDB = '123'
DATABASE_FILE = 'historique_matchs.csv'
CACHE_STATS_FILE = 'cache_stats_equipes.json'
SAISON_PASSEE = "2023-2024"

# --- FONCTIONS ---
def charger_cache():
    if os.path.exists(CACHE_STATS_FILE):
        with open(CACHE_STATS_FILE, 'r') as f: return json.load(f)
    return {}

def sauvegarder_cache(cache):
    with open(CACHE_STATS_FILE, 'w') as f: json.dump(cache, f, indent=4)

def charger_base_de_donnees():
    if os.path.exists(DATABASE_FILE):
        df = pd.read_csv(DATABASE_FILE, dtype={'ID Match': str})
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        return df
    else:
        return pd.DataFrame(columns=[
            'ID Match', 'Date', 'Ligue', 'Équipe Domicile', 'Équipe Extérieur',
            'Score Domicile Final', 'Score Extérieur Final', 'Cote Domicile', 'Cote Nul', 'Cote Extérieur',
            'V_Saison_Prec_Dom', 'N_Saison_Prec_Dom', 'D_Saison_Prec_Dom', 'BM_Saison_Prec_Dom', 'BE_Saison_Prec_Dom',
            'V_Saison_Prec_Ext', 'N_Saison_Prec_Ext', 'D_Saison_Prec_Ext', 'BM_Saison_Prec_Ext', 'BE_Saison_Prec_Ext',
            'H2H_V_Dom (5)', 'H2H_N (5)', 'H2H_V_Ext (5)'
        ])

def scanner_nouveaux_matchs():
    print(f"🔍 Scan des APIs pour de nouveaux matchs...")
    nouveaux_matchs = []
    for nom_ligue, ids_ligue in LEAGUES.items():
        url_sportsdb = f"https://www.thesportsdb.com/api/v1/json/{API_KEY_SPORTSDB}/eventsnextleague.php?id={ids_ligue['id_db']}"
        try:
            response = requests.get(url_sportsdb)
            matchs = response.json().get('events') or []
            for match in matchs:
                nouveaux_matchs.append({'ID Match': str(match.get('idEvent')), 'Date': match.get('dateEvent'), 'Ligue': nom_ligue, 'Équipe Domicile': match.get('strHomeTeam'), 'Équipe Extérieur': match.get('strAwayTeam')})
        except (requests.exceptions.RequestException, json.JSONDecodeError):
            print(f"Réponse invalide pour la ligue {nom_ligue}, on continue.")
    print(f"✅ Scan terminé. {len(nouveaux_matchs)} matchs trouvés.")
    return nouveaux_matchs

def get_classement_saison(id_ligue, saison, cache):
    cle_cache = f"stats_{id_ligue}_{saison}"
    if cle_cache in cache: return cache[cle_cache]
    print(f"   -> API call : Récupération du classement pour la ligue {id_ligue}, saison {saison}...")
    url = f"https://www.thesportsdb.com/api/v1/json/{API_KEY_SPORTSDB}/lookuptable.php?l={id_ligue}&s={saison}"
    try:
        response = requests.get(url)
        classement = response.json().get('table') or []
        cache[cle_cache] = classement
    except json.JSONDecodeError:
        print(f"     L'API a renvoyé une réponse invalide. On l'ignore.")
        classement = []
    time.sleep(1)
    return classement

def get_stats_h2h(nom_dom, nom_ext, cache):
    cle_cache = f"h2h_{nom_dom}_vs_{nom_ext}"
    if cle_cache in cache: return cache[cle_cache]
    print(f"   -> API call : Récupération H2H pour {nom_dom} vs {nom_ext}...")
    url = f"https://www.thesportsdb.com/api/v1/json/{API_KEY_SPORTSDB}/searchevents.php?e={nom_dom.replace(' ', '_')}_vs_{nom_ext.replace(' ', '_')}"
    try:
        response = requests.get(url)
        matchs_passes = response.json().get('event') or []
    except (requests.exceptions.RequestException, json.JSONDecodeError):
        matchs_passes = []
    stats = {'V_Dom': 0, 'N': 0, 'V_Ext': 0}
    for match in matchs_passes[:5]:
        if match.get('intHomeScore') is not None and match.get('intAwayScore') is not None:
            score_dom, score_ext = int(match['intHomeScore']), int(match['intAwayScore'])
            gagnant = None
            if score_dom > score_ext: gagnant = match['strHomeTeam']
            elif score_ext > score_dom: gagnant = match['strAwayTeam']
            else: stats['N'] += 1
            if gagnant:
                if gagnant == nom_dom: stats['V_Dom'] += 1
                elif gagnant == nom_ext: stats['V_Ext'] += 1
    cache[cle_cache] = stats
    time.sleep(1)
    return stats

if __name__ == "__main__":
    df = charger_base_de_donnees()
    stats_cache = charger_cache()
    matchs_trouves = scanner_nouveaux_matchs()
    matchs_a_ajouter = [m for m in matchs_trouves if m['ID Match'] not in df['ID Match'].values]
    if matchs_a_ajouter:
        print(f"➕ {len(matchs_a_ajouter)} nouveau(x) match(s) à analyser...")
        lignes_a_concatener = []
        for match in matchs_a_ajouter:
            print(f"  Analyse de : {match['Équipe Domicile']} vs {match['Équipe Extérieur']}...")
            id_ligue = next((v['id_db'] for k, v in LEAGUES.items() if k == match['Ligue']), None)
            classement_prec = get_classement_saison(id_ligue, SAISON_PASSEE, stats_cache)
            stats_dom_prec = next((e for e in classement_prec if e['strTeam'] == match['Équipe Domicile']), {})
            stats_ext_prec = next((e for e in classement_prec if e['strTeam'] == match['Équipe Extérieur']), {})
            stats_h2h = get_stats_h2h(match['Équipe Domicile'], match['Équipe Extérieur'], stats_cache)
            nouvelle_ligne_dict = {
                'ID Match': match['ID Match'], 'Date': match['Date'], 'Ligue': match['Ligue'],
                'Équipe Domicile': match['Équipe Domicile'], 'Équipe Extérieur': match['Équipe Extérieur'],
                'V_Saison_Prec_Dom': stats_dom_prec.get('intWin'), 'N_Saison_Prec_Dom': stats_dom_prec.get('intDraw'), 'D_Saison_Prec_Dom': stats_dom_prec.get('intLoss'),
                'BM_Saison_Prec_Dom': stats_dom_prec.get('intGoalsFor'), 'BE_Saison_Prec_Dom': stats_dom_prec.get('intGoalsAgainst'),
                'V_Saison_Prec_Ext': stats_ext_prec.get('intWin'), 'N_Saison_Prec_Ext': stats_ext_prec.get('intDraw'), 'D_Saison_Prec_Ext': stats_ext_prec.get('intLoss'),
                'BM_Saison_Prec_Ext': stats_ext_prec.get('intGoalsFor'), 'BE_Saison_Prec_Ext': stats_ext_prec.get('intGoalsAgainst'),
                'H2H_V_Dom (5)': stats_h2h['V_Dom'], 'H2H_N (5)': stats_h2h['N'], 'H2H_V_Ext (5)': stats_h2h['V_Ext']
            }
            lignes_a_concatener.append(nouvelle_ligne_dict)
        df = pd.concat([df, pd.DataFrame(lignes_a_concatener)], ignore_index=True)
    else:
        print("ℹ️ Aucun nouveau match à ajouter.")
    
    df.to_csv(DATABASE_FILE, index=False)
    sauvegarder_cache(stats_cache)
    print(f"\n💾 Base de données et cache de stats mis à jour.")