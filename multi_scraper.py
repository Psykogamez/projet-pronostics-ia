import requests
from bs4 import BeautifulSoup
import json

# On simule un navigateur pour être accepté par les sites
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

# --- ROBOT 1 : UNIBET ---
def scrape_unibet():
    print("--- 🤖 Lancement du robot sur Unibet.fr ---")
    url = "https://www.unibet.fr/sport/football/ligue-1"
    try:
        page = requests.get(url, headers=HEADERS)
        page.raise_for_status()
        soup = BeautifulSoup(page.content, "html.parser")
        scripts = soup.find_all("script", type="application/ld+json")
        if not scripts:
            print("❌ Aucune donnée trouvée.")
            return

        for script in scripts:
            if script.string:
                data = json.loads(script.string)
                if data.get('@type') == 'SportsEvent':
                    equipe_dom = data['homeTeam']['name']
                    equipe_ext = data['awayTeam']['name']
                    if 'offers' in data and data['offers'] and 'itemOffered' in data['offers'][0] and len(data['offers'][0]['itemOffered']) >= 3:
                        cote_1 = data['offers'][0]['itemOffered'][0].get('price')
                        cote_N = data['offers'][0]['itemOffered'][1].get('price')
                        cote_2 = data['offers'][0]['itemOffered'][2].get('price')
                        print(f"⚽ {equipe_dom} vs {equipe_ext} | Cotes: {cote_1} / {cote_N} / {cote_2}")
    except Exception as e:
        print(f"❌ Erreur lors du scraping d'Unibet : {e}")

# --- ROBOT 2 : BETCLIC ---
def scrape_betclic():
    print("\n--- 🤖 Lancement du robot sur Betclic.fr ---")
    url = "https://www.betclic.fr/football/ligue-1-uber-eats-s1"
    try:
        page = requests.get(url, headers=HEADERS)
        page.raise_for_status()
        soup = BeautifulSoup(page.content, "html.parser")
        # La structure de Betclic est souvent très dynamique
        matchs = soup.find_all("div", class_="groupEvents_card")
        if not matchs:
            print("❌ Aucune donnée trouvée (ou structure du site modifiée).")
            return
        for match in matchs:
            equipes = match.find_all("span", class_="cardEvent_competitorName")
            cotes = match.find_all("span", class_="oddValue")
            if len(equipes) >= 2 and len(cotes) >= 3:
                equipe_dom = equipes[0].text.strip()
                equipe_ext = equipes[1].text.strip()
                cote_1 = cotes[0].text.strip()
                cote_N = cotes[1].text.strip()
                cote_2 = cotes[2].text.strip()
                print(f"⚽ {equipe_dom} vs {equipe_ext} | Cotes: {cote_1} / {cote_N} / {cote_2}")
    except Exception as e:
        print(f"❌ Erreur lors du scraping de Betclic : {e}")

# --- ROBOT 3 : WINAMAX ---
def scrape_winamax():
    print("\n--- 🤖 Lancement du robot sur Winamax.fr ---")
    # Winamax utilise une API interne, on va tenter de la deviner
    url_api = "https://www.winamax.fr/paris-sportifs/sports/1/1" # L'ID pour le foot est souvent 1
    try:
        page = requests.get(url_api, headers=HEADERS)
        page.raise_for_status()
        data = page.json() # On s'attend à une réponse JSON
        
        # Cette partie est très hypothétique car la structure de l'API peut être complexe
        if 'matches' in data:
            for match_id, match_data in data['matches'].items():
                if match_data.get('competitionName') == "Ligue 1":
                    equipe_dom = match_data['competitor1']
                    equipe_ext = match_data['competitor2']
                    # On suppose que les cotes sont dans une clé 'odds'
                    cotes = match_data.get('odds')
                    if cotes and len(cotes) >= 3:
                        print(f"⚽ {equipe_dom} vs {equipe_ext} | Cotes: {cotes[0]} / {cotes[1]} / {cotes[2]}")
        else:
            print("❌ Structure de l'API Winamax non reconnue ou modifiée.")

    except Exception as e:
        print(f"❌ Erreur lors du scraping de Winamax (probablement via une page HTML et non une API) : {e}")


# --- ROBOT 4 : PARIONS SPORT ---
def scrape_parionssport():
    print("\n--- 🤖 Lancement du robot sur ParionsSport.fdj.fr ---")
    url = "https://www.enligne.parionssport.fdj.fr/paris-football/france/ligue-1-uber-eats"
    try:
        page = requests.get(url, headers=HEADERS)
        page.raise_for_status()
        soup = BeautifulSoup(page.content, "html.parser")
        matchs = soup.find_all("div", class_="psel-market--3-selections") # Une classe souvent utilisée pour le 1N2
        if not matchs:
            print("❌ Aucune donnée trouvée (ou structure du site modifiée).")
            return
        for match in matchs:
            # Les noms sont souvent dans un lien 'a' avec un titre
            titre = match.find("a", class_="psel-details__name")
            if titre:
                equipe_dom, equipe_ext = titre.text.strip().split(" - ")
                cotes = match.find_all("span", class_="psel-outcome__odds")
                if len(cotes) >= 3:
                    cote_1 = cotes[0].text.strip()
                    cote_N = cotes[1].text.strip()
                    cote_2 = cotes[2].text.strip()
                    print(f"⚽ {equipe_dom} vs {equipe_ext} | Cotes: {cote_1} / {cote_N} / {cote_2}")
    except Exception as e:
        print(f"❌ Erreur lors du scraping de Parions Sport : {e}")


# --- Lancement du Multi-Robot ---
if __name__ == "__main__":
    scrape_unibet()
    scrape_betclic()
    scrape_winamax()
    scrape_parionssport()