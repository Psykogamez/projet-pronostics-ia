from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

DRIVER_PATH = './chromedriver.exe'
URL_LIGUE1_FBREF = "https://fbref.com/en/comps/13/schedule/Ligue-1-Scores-and-Fixtures"

def scrape_xg_fbref():
    print("🤖 Lancement du robot lecteur de xG sur FBref.com (version corrigée)...")
    
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    service = Service(DRIVER_PATH)
    driver = webdriver.Chrome(service=service, options=options)
    
    try:
        driver.get(URL_LIGUE1_FBREF)
        
        print("   -> Page ouverte. Recherche de la bannière de cookies...")
        time.sleep(3)

        # --- GESTION DES COOKIES CORRIGÉE AVEC VOTRE INFORMATION ---
        try:
            # On attend que le bouton avec le texte "Accepter tout" soit cliquable
            bouton_accepter = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Accepter tout')]"))
            )
            print("   -> Bannière de cookies trouvée. Clic sur 'Accepter tout'.")
            bouton_accepter.click()
            time.sleep(2) # On attend que la bannière disparaisse
        except:
            print("   -> Pas de bannière de cookies visible ou déjà acceptée.")

        # Le reste du script est identique
        print("   -> Attente du chargement du tableau des matchs...")
        tableau_resultats = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "table.stats_table"))
        )
        
        derniers_matchs = tableau_resultats.find_elements(By.XPATH, ".//td[@data-stat='match_report']/a")
        
        if not derniers_matchs:
            print("❌ Aucun rapport de match trouvé.")
            return

        lien_dernier_match = derniers_matchs[-1].get_attribute('href')
        print(f"✅ Dernier rapport de match trouvé. Navigation vers la page...")
        
        driver.get(lien_dernier_match)
        
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "team_stats_extra")))
        
        xg_dom_element = driver.find_element(By.XPATH, "(//th[text()='Expected Goals']/following-sibling::td)[1]")
        xg_ext_element = driver.find_element(By.XPATH, "(//th[text()='Expected Goals']/following-sibling::td)[2]")
        
        equipe_dom = driver.find_element(By.XPATH, "(//div[@class='scorebox']//strong/a)[1]").text
        equipe_ext = driver.find_element(By.XPATH, "(//div[@class='scorebox']//strong/a)[2]").text
        
        if xg_dom_element and xg_ext_element:
            xg_dom = xg_dom_element.text
            xg_ext = xg_ext_element.text
            print("\n--- EXTRACTION RÉUSSIE ---")
            print(f"⚽ Pour le match : {equipe_dom} vs {equipe_ext}")
            print(f"   -> xG Domicile : {xg_dom}")
            print(f"   -> xG Extérieur : {xg_ext}")

    except Exception as e:
        print(f"❌ Une erreur est survenue lors du scraping de FBref : {e}")
    finally:
        driver.quit()
        print("Navigateur fermé.")

if __name__ == "__main__":
    scrape_xg_fbref()