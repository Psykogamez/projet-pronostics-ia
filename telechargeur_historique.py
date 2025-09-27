import requests
import os

# --- CONFIGURATION ---

# On génère automatiquement la liste des saisons de 2000-2001 à 2024-2025
saisons_europe = []
for annee in range(0, 25): # de 00 (2000) à 24 (2024) pour la saison 24-25
    saison_str = f"{annee:02d}{(annee + 1):02d}"
    saisons_europe.append(saison_str)

# On génère les saisons par année civile pour les autres ligues
saisons_annuelles = [str(annee) for annee in range(2021, 2026)] # 2021, 2022, 2023, 2024, 2025

DONNEES_A_TELECHARGER = {
    # Ligues Européennes
    "PremierLeague": {"code": "E0", "saisons": saisons_europe},
    "Ligue1": {"code": "F1", "saisons": saisons_europe},
    "LaLiga": {"code": "SP1", "saisons": saisons_europe},
    "SerieA": {"code": "I1", "saisons": saisons_europe},
    "Bundesliga": {"code": "D1", "saisons": saisons_europe},
    "Netherlands_Eredivisie": {"code": "N1", "saisons": saisons_europe},
    "Portugal_Liga1": {"code": "P1", "saisons": saisons_europe},
    "Belgium_Jupiler": {"code": "B1", "saisons": saisons_europe},
    "Turkey_Ligi1": {"code": "T1", "saisons": saisons_europe},
    "England_Championship": {"code": "E1", "saisons": saisons_europe},
    "France_Ligue2": {"code": "F2", "saisons": saisons_europe},
    "Germany_Bundesliga2": {"code": "D2", "saisons": saisons_europe},
    "Italy_SerieB": {"code": "I2", "saisons": saisons_europe},
    "Spain_LaLiga2": {"code": "SP2", "saisons": saisons_europe},
    "Scotland_Premiership": {"code": "SC0", "saisons": saisons_europe},
    "Greece_Superleague": {"code": "G1", "saisons": saisons_europe},
    
    # Ligues par Année Civile
    "Argentina_Primera": {"code": "ARG", "saisons": saisons_annuelles},
    "Brazil_SerieA": {"code": "BRA", "saisons": saisons_annuelles},
    "China_SuperLeague": {"code": "CHN", "saisons": saisons_annuelles},
    "Finland_Veikkausliiga": {"code": "FIN", "saisons": saisons_annuelles},
    "Ireland_Premier": {"code": "IRL", "saisons": saisons_annuelles},
    "Japan_JLeague": {"code": "JPN", "saisons": saisons_annuelles},
    "Norway_Eliteserien": {"code": "NOR", "saisons": saisons_annuelles},
    "Sweden_Allsvenskan": {"code": "SWE", "saisons": saisons_annuelles},
    "USA_MLS": {"code": "USA", "saisons": saisons_annuelles},
}
DOSSIER_HISTORIQUE = "historique_csv"
BASE_URL = "https://www.football-data.co.uk/mmz4281"

# --- SCRIPT PRINCIPAL ---
if __name__ == "__main__":
    if not os.path.exists(DOSSIER_HISTORIQUE):
        os.makedirs(DOSSIER_HISTORIQUE)
        print(f"📁 Dossier '{DOSSIER_HISTORIQUE}' créé.")

    print("🚀 Lancement de la mise à jour massive des archives (2000-Aujourd'hui)...")
    
    for nom_championnat, infos in DONNEES_A_TELECHARGER.items():
        print(f"\n--- Traitement de : {nom_championnat} ---")
        for saison in infos['saisons']:
            url = f"{BASE_URL}/{saison}/{infos['code']}.csv"
            
            # Gestion des noms de saison
            if len(saison) == 4 and saison.isdigit() and int(saison[:2]) < 90:
                annee_debut, annee_fin = saison[:2], saison[2:]
                nom_saison_propre = f"20{annee_debut}-20{annee_fin}"
            else:
                 nom_saison_propre = saison

            nom_fichier = f"{nom_championnat}_{nom_saison_propre}.csv"
            chemin_complet = os.path.join(DOSSIER_HISTORIQUE, nom_fichier)

            if os.path.exists(chemin_complet):
                print(f"   -> {nom_fichier} existe déjà. Ignoré.")
                continue

            try:
                print(f"   -> Téléchargement de {nom_fichier}...")
                response = requests.get(url)
                response.raise_for_status() 
                
                if response.text.startswith("Div,Date,Time") or response.text.startswith("Div,Date"):
                    with open(chemin_complet, 'w', encoding='latin1') as f:
                        f.write(response.text)
                    print(f"   ✅ Fichier valide sauvegardé.")
                else:
                    print(f"   ⚠️ Fichier corrompu (HTML détecté). Rejeté.")

            except requests.exceptions.HTTPError:
                print(f"   ❌ Fichier non trouvé pour la saison {nom_saison_propre}. Ignoré.")
            except Exception as e:
                print(f"   ❌ Une erreur est survenue : {e}")
    
    print("\n🎉 Mise à jour des archives terminée !")