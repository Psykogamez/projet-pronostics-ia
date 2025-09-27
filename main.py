import requests
import json
from datetime import date

# --- CONFIGURATION ---
API_KEY_SPORTSDB = '123' 
API_KEY_ODDSAPI = '2647908df30a6c6a6dfd5ec3e8623fb1'
LEAGUE_ID_SPORTSDB = '4328'
SPORT = 'soccer_epl'
REGION = 'eu'
CACHE_FILE = 'cache_pronostics.json'

# --- FONCTIONS DU CACHE ---
def charger_cache():
    try:
        with open(CACHE_FILE, 'r') as f: return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError): return {}

def sauvegarder_cache(cache):
    with open(CACHE_FILE, 'w') as f: json.dump(cache, f, indent=4)

# --- FONCTION DE PRONOSTIC ---
def trouver_favori(match_odds):
    equipe_domicile = match_odds['home_team']
    equipe_exterieur = match_odds['away_team']
    for bookmaker in match_odds['bookmakers']:
        if bookmaker['markets'][0]['key'] == 'h2h':
            cotes = bookmaker['markets'][0]['outcomes']
            cote_domicile, cote_exterieur = cotes[0]['price'], cotes[1]['price']
            if cote_domicile < cote_exterieur: return equipe_domicile
            elif cote_exterieur < cote_domicile: return equipe_exterieur
            else: return "Indécis (cotes égales)"
    return "Aucune cote H2H trouvée"

# --- FONCTION D'ANALYSE DE FORME ---
def calculer_score_forme(id_equipe, nom_equipe):
    try:
        url_resultats = f"https://www.thesportsdb.com/api/v1/json/{API_KEY_SPORTSDB}/eventslast.php?id={id_equipe}"
        response = requests.get(url_resultats)
        if response.status_code == 200:
            data = response.json()
            derniers_matchs = data.get('results')
            if not derniers_matchs: return 0
            score = 0
            for match in derniers_matchs:
                if match['intHomeScore'] is None or match['intAwayScore'] is None: continue
                score_domicile, score_exterieur = int(match['intHomeScore']), int(match['intAwayScore'])
                if match['strHomeTeam'] == nom_equipe:
                    if score_domicile > score_exterieur: score += 3
                    elif score_domicile == score_exterieur: score += 1
                elif match['strAwayTeam'] == nom_equipe:
                    if score_exterieur > score_domicile: score += 3
                    elif score_exterieur == score_domicile: score += 1
            return score
        return 0
    except Exception: return 0

# --- SCRIPT PRINCIPAL ---
cache = charger_cache()
aujourdhui = str(date.today())

print("--- Analyse des pronostics et de la forme ---")
try:
    url_sportsdb = f"https://www.thesportsdb.com/api/v1/json/{API_KEY_SPORTSDB}/eventsnextleague.php?id={LEAGUE_ID_SPORTSDB}"
    response_sportsdb = requests.get(url_sportsdb)
    
    if response_sportsdb.status_code == 200:
        matchs_a_venir = response_sportsdb.json().get('events')
        if matchs_a_venir:
            print(f"{len(matchs_a_venir)} matchs à venir trouvés pour analyse.\n")
            cotes_api = None
            for match in matchs_a_venir:
                equipe_domicile, equipe_exterieur = match.get('strHomeTeam'), match.get('strAwayTeam')
                id_domicile, id_exterieur = match.get('idHomeTeam'), match.get('idAwayTeam')
                date_match, id_match = match.get('dateEvent'), match.get('idEvent')

                if id_match in cache and cache[id_match].get('date_cache') == aujourdhui:
                    pronostic = cache[id_match]['pronostic']
                    source_prono = "[CACHE]"
                else:
                    source_prono = "[API]"
                    if cotes_api is None:
                        print("Contact de The Odds API (consommation de 1 crédit)...")
                        url_oddsapi = f"https://api.the-odds-api.com/v4/sports/{SPORT}/odds/?apiKey={API_KEY_ODDSAPI}&regions={REGION}&markets=h2h"
                        response_oddsapi = requests.get(url_oddsapi)
                        cotes_api = response_oddsapi.json() if response_oddsapi.status_code == 200 else []
                    
                    pronostic = "Non trouvé"
                    for match_odds in cotes_api:
                        if (equipe_domicile in match_odds['home_team'] and equipe_exterieur in match_odds['away_team']):
                            pronostic = trouver_favori(match_odds)
                            cache[id_match] = {'pronostic': pronostic, 'date_cache': aujourdhui}
                            break
                
                score_forme_domicile = calculer_score_forme(id_domicile, equipe_domicile)
                score_forme_exterieur = calculer_score_forme(id_exterieur, equipe_exterieur)

                print(f"- Match: {equipe_domicile} vs {equipe_exterieur} ({date_match})")
                print(f"  > Favori (cotes): {pronostic} {source_prono}")
                print(f"  > Forme Domicile: {score_forme_domicile}/15 | Forme Extérieur: {score_forme_exterieur}/15\n")

            sauvegarder_cache(cache)
            print("Analyse terminée. Cache de pronostics mis à jour.")
except requests.exceptions.RequestException as e:
    print(f"Une erreur de connexion est survenue : {e}")