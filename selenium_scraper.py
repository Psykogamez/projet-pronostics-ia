from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# Chemin vers le pilote que tu as téléchargé
# Si chromedriver.exe est dans le même dossier, tu peux juste mettre 'chromedriver.exe'
DRIVER_PATH = './chromedriver.exe' 
URL_WINAMAX_L1 = "https://www.winamax.fr/paris-sportifs/sports/1/1/4" # URL directe pour la Ligue 1

def scrape_cotes_winamax_selenium():
    print("🤖 Lancement du navigateur fantôme avec Selenium sur Winamax.fr...")
    
    # Configuration pour rendre le navigateur plus discret
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  # Pour que le navigateur ne s'ouvre pas visuellement
    options.add_argument("--disable-gpu")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    service = Service(DRIVER_PATH)
    driver = webdriver.Chrome(service=service, options=options)
    
    try:
        # 1. Le navigateur ouvre la page
        driver.get(URL_WINAMAX_L1)
        
        # 2. On attend jusqu'à 10 secondes que les matchs apparaissent
        # C'est l'étape cruciale : on laisse le temps au JavaScript de charger les données
        print("   -> Page ouverte. Attente du chargement des cotes...")
        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".match-container"))
        )
        
        # 3. Une fois les données chargées, on les extrait
        matchs = driver.find_elements(By.CSS_SELECTOR, ".match-container")
        
        if not matchs:
            print("❌ Aucun match trouvé. Il est possible qu'il n'y ait pas de match ouvert aux paris.")
            return

        print(f"✅ {len(matchs)} match(s) trouvé(s). Extraction :\n")
        
        for match in matchs:
            # On extrait les noms des équipes
            equipes = match.find_elements(By.CSS_SELECTOR, ".competitor-name")
            # On extrait les cotes
            cotes = match.find_elements(By.CSS_SELECTOR, ".odds")
            
            if len(equipes) >= 2 and len(cotes) >= 3:
                equipe_dom = equipes[0].text.strip()
                equipe_ext = equipes[1].text.strip()
                cote_1 = cotes[0].text.strip()
                cote_N = cotes[1].text.strip()
                cote_2 = cotes[2].text.strip()
                
                print(f"⚽ {equipe_dom} vs {equipe_ext}")
                print(f"   Cotes 1N2 : {cote_1} | {cote_N} | {cote_2}\n")

    except Exception as e:
        print(f"❌ Une erreur est survenue lors du scraping avec Selenium : {e}")
    finally:
        # 4. On ferme le navigateur, c'est très important
        driver.quit()
        print("Navigateur fantôme fermé.")

# --- Lancement du Script ---
if __name__ == "__main__":
    scrape_cotes_winamax_selenium()