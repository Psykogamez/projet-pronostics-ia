from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

DRIVER_PATH = './chromedriver.exe'
URL_ODDSPORTAL_L1 = "https://www.oddsportal.com/football/france/ligue-1/"

def scrape_cotes_oddsportal():
    print("🤖 Lancement du robot de la dernière chance sur Oddsportal.com...")
    
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    service = Service(DRIVER_PATH)
    driver = webdriver.Chrome(service=service, options=options)
    
    try:
        driver.get(URL_ODDSPORTAL_L1)
        
        print("   -> Page ouverte. Attente pour gérer les interactions...")
        time.sleep(5)

        try:
            bouton_cookies = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler"))
            )
            print("   -> Bannière de cookies trouvée. Clic sur 'Accepter'.")
            bouton_cookies.click()
            time.sleep(3)
        except:
            print("   -> Pas de bannière de cookies visible.")

        try:
            bouton_fermer_popup = WebDriverWait(driver, 7).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label='Close']"))
            )
            print("   -> Pop-up trouvé. Clic pour le fermer.")
            bouton_fermer_popup.click()
            time.sleep(2)
        except:
            print("   -> Pas de pop-up trouvé.")

        print("   -> Attente du chargement des matchs...")
        WebDriverWait(driver, 15).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.eventRow"))
        )
        
        matchs = driver.find_elements(By.CSS_SELECTOR, "div.eventRow")
        
        if not matchs:
            print("❌ Aucun match trouvé sur la page.")
            return

        print(f"✅ {len(matchs)} conteneurs de match trouvés. Tentative d'extraction...\n")
        
        cotes_extraites = 0
        for match in matchs:
            try:
                # Sélecteurs de secours, plus génériques
                nom_match_element = match.find_element(By.CSS_SELECTOR, "a.event-name")
                cotes_elements = match.find_elements(By.CSS_SELECTOR, "a.odds p") # On cible le texte à l'intérieur du lien
                
                if nom_match_element and len(cotes_elements) >= 3:
                    noms = nom_match_element.text.strip().split(' - ')
                    equipe_dom = noms[0]
                    equipe_ext = noms[1]
                    
                    cote_1 = cotes_elements[0].text.strip()
                    cote_N = cotes_elements[1].text.strip()
                    cote_2 = cotes_elements[2].text.strip()

                    if cote_1 and cote_N and cote_2:
                        print(f"⚽ {equipe_dom} vs {equipe_ext}")
                        print(f"   Cotes Moyennes 1N2 : {cote_1} | {cote_N} | {cote_2}\n")
                        cotes_extraites += 1
            except Exception:
                # Si une ligne n'est pas un match, on l'ignore silencieusement
                continue
        
        if cotes_extraites == 0:
            print("---")
            print("❌ L'extraction a échoué. Le robot a bien trouvé les matchs, mais n'a pas pu lire leur contenu.")
            print("   Cela confirme que la structure interne du site est trop complexe ou protégée.")

    except Exception as e:
        print(f"❌ Une erreur est survenue lors du scraping d'Oddsportal : {e}")
    finally:
        driver.quit()
        print("Navigateur fermé.")

if __name__ == "__main__":
    scrape_cotes_oddsportal()