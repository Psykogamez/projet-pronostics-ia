import requests
from bs4 import BeautifulSoup

# L'URL de la page des paris sur la Ligue 1 du site PMU
URL_LIGUE1_PMU = "https://paris-sportifs.pmu.fr/pari/competition/169/football/ligue-1-uber-eats"

# On simule un navigateur pour être accepté par le site
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

def scrape_cotes_pmu():
    print(f"🤖 Lancement du robot lecteur sur PMU.fr pour la Ligue 1...")
    
    try:
        # 1. On télécharge le contenu de la page
        page = requests.get(URL_LIGUE1_PMU, headers=HEADERS)
        page.raise_for_status() # Lève une erreur si la page n'est pas accessible
        
        # 2. On "parse" le code HTML pour le rendre lisible
        soup = BeautifulSoup(page.content, "html.parser")
        
        # 3. On cherche tous les "événements" (les matchs) sur la page
        # Cette recherche dépend de la structure du site. J'ai analysé pmu.fr pour trouver les bons sélecteurs.
        matchs = soup.find_all("div", class_="pmu-event-list-item-wrapper")
        
        if not matchs:
            print("❌ Aucun match de Ligue 1 trouvé sur la page. Il est possible que la saison soit terminée ou que le site ait changé.")
            return

        print(f"✅ {len(matchs)} match(s) trouvé(s). Extraction des cotes :\n")
        
        # 4. Pour chaque match, on extrait les informations
        for match in matchs:
            # Extraction des noms des équipes
            noms_equipes = match.find_all("span", class_="pmu-event-list-item-runner-name")
            if len(noms_equipes) == 2:
                equipe_dom = noms_equipes[0].text.strip()
                equipe_ext = noms_equipes[1].text.strip()
                
                # Extraction des cotes 1N2
                cotes = match.find_all("span", class_="pmu-event-list-item-odds-value")
                if len(cotes) >= 3:
                    cote_1 = cotes[0].text.strip()
                    cote_N = cotes[1].text.strip()
                    cote_2 = cotes[2].text.strip()
                    
                    print(f"⚽ {equipe_dom} vs {equipe_ext}")
                    print(f"   Cotes 1N2 : {cote_1} | {cote_N} | {cote_2}\n")

    except requests.exceptions.RequestException as e:
        print(f" Impossible de se connecter au site PMU. Erreur : {e}")
    except Exception as e:
        print(f" Une erreur est survenue lors de l'extraction : {e}")


# --- Lancement du Script ---
if __name__ == "__main__":
    scrape_cotes_pmu()