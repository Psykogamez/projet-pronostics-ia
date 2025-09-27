import pandas as pd
import os
import glob
import time
import joblib
from sklearn.preprocessing import LabelEncoder
import json

# --- CONFIGURATION ---
HISTORIQUE_CSV_FOLDER = 'historique_csv'
MODEL_FILE = 'modele_analyste_final.pkl'
LABEL_ENCODER_FILE = 'label_encoder.pkl'
MASTER_DATABASE_FILE = 'master_database.csv'

FEATURES_ANALYSTE = [
    'B365H', 'B365D', 'B365A', 'Forme_BM_Dom_5M', 'Forme_BE_Dom_5M',
    'Forme_BM_Ext_5M', 'Forme_BE_Ext_5M', 'H2H_Dom_Wins', 'H2H_Draws', 'H2H_Away_Wins',
    'Classement_Dom', 'Classement_Ext', 'Forme_Pts_Dom_5M', 'Forme_Pts_Ext_5M',
    'Diff_Classement', 'Diff_Forme_BM', 'Diff_Forme_BE', 'Diff_H2H'
]

print("Lancement de la mise à jour complète... CE PROCESSUS EST EXTRÊMEMENT LONG.")

# --- 1. CHARGER ET FUSIONNER ---
tous_les_fichiers_csv = glob.glob(os.path.join(HISTORIQUE_CSV_FOLDER, "*.csv"))
if not tous_les_fichiers_csv:
    print(f"❌ Erreur : Aucun fichier CSV trouvé dans '{HISTORIQUE_CSV_FOLDER}'.")
    exit()
liste_dataframes = [pd.read_csv(f, encoding='latin1', on_bad_lines='skip') for f in tous_les_fichiers_csv]
df_complet = pd.concat(liste_dataframes, ignore_index=True)
print(f"Étape 1/5 : Fusion de {len(tous_les_fichiers_csv)} fichiers terminée.")

# --- 2. NETTOYER ---
print("Étape 2/5 : Nettoyage de la base de données...")
colonnes_essentielles = ['Div', 'Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', 'FTR', 'B365H', 'B365D', 'B365A']
colonnes_a_garder = [col for col in colonnes_essentielles if col in df_complet.columns]
df_nettoye = df_complet[colonnes_a_garder].copy()
df_nettoye.dropna(subset=['Date', 'HomeTeam', 'AwayTeam', 'FTHG', 'FTAG', 'FTR'], inplace=True)
df_nettoye['Date'] = pd.to_datetime(df_nettoye['Date'], dayfirst=True, errors='coerce')
df_nettoye.dropna(subset=['Date'], inplace=True)
df_nettoye.sort_values(by='Date', inplace=True)
df_nettoye.reset_index(drop=True, inplace=True)
print("   -> Nettoyage terminé.")

# --- 3. CALCULER TOUTES LES FEATURES (LA PARTIE LA PLUS LONGUE) ---
print("Étape 3/5 : Calcul des features... (plusieurs heures)")

# --- 3a. Calcul de la Forme ---
print("   -> 3a. Calcul de la Forme (Buts)...")
# ... (Copie de la Cellule 3 du Notebook) ...
def get_derniers_matchs(equipe, date_match, df):
    return df[((df['HomeTeam'] == equipe) | (df['AwayTeam'] == equipe)) & (df['Date'] < date_match)].tail(5)
bm_d, be_d, bm_e, be_e = [], [], [], []
for index, match in df_nettoye.iterrows():
    ed, ee, dm = match['HomeTeam'], match['AwayTeam'], match['Date']
    dmd = get_derniers_matchs(ed, dm, df_nettoye)
    dme = get_derniers_matchs(ee, dm, df_nettoye)
    bmd, bed = (dmd.apply(lambda r: r['FTHG'] if r['HomeTeam']==ed else r['FTAG'], axis=1).mean(), dmd.apply(lambda r: r['FTAG'] if r['HomeTeam']==ed else r['FTHG'], axis=1).mean()) if not dmd.empty else (0,0)
    bme, bee = (dme.apply(lambda r: r['FTHG'] if r['HomeTeam']==ee else r['FTAG'], axis=1).mean(), dme.apply(lambda r: r['FTAG'] if r['HomeTeam']==ee else r['FTHG'], axis=1).mean()) if not dme.empty else (0,0)
    bm_d.append(bmd); be_d.append(bed); bm_e.append(bme); be_e.append(bee)
df_nettoye['Forme_BM_Dom_5M']=bm_d; df_nettoye['Forme_BE_Dom_5M']=be_d; df_nettoye['Forme_BM_Ext_5M']=bm_e; df_nettoye['Forme_BE_Ext_5M']=be_e

# --- 3b. Calcul des H2H ---
print("   -> 3b. Calcul des H2H...")
# ... (Copie de la Cellule 4 du Notebook) ...
h2h_dw, h2h_d, h2h_aw = [], [], []
for index, row in df_nettoye.iterrows():
    ht, at, md = row['HomeTeam'], row['AwayTeam'], row['Date']
    h2h_df = df_nettoye[(df_nettoye['Date'] < md) & (((df_nettoye['HomeTeam'] == ht) & (df_nettoye['AwayTeam'] == at)) | ((df_nettoye['HomeTeam'] == at) & (df_nettoye['AwayTeam'] == ht)))].tail(5)
    dw, d, aw = 0, 0, 0
    if not h2h_df.empty:
        for _, h2h_row in h2h_df.iterrows():
            g = None
            if h2h_row['FTR'] == 'H': g = h2h_row['HomeTeam']
            elif h2h_row['FTR'] == 'A': g = h2h_row['AwayTeam']
            else: d += 1
            if g:
                if g == ht: dw += 1
                elif g == at: aw += 1
    h2h_dw.append(dw); h2h_d.append(d); h2h_aw.append(aw)
df_nettoye['H2H_Dom_Wins']=h2h_dw; df_nettoye['H2H_Draws']=h2h_d; df_nettoye['H2H_Away_Wins']=h2h_aw

# --- 3c. Calcul des Classements ---
print("   -> 3c. Calcul des Classements...")
# ... (Copie de la Cellule 5 du Notebook) ...
def get_saison(date): return f"{date.year}-{date.year + 1}" if date.month >= 8 else f"{date.year - 1}-{date.year}"
df_nettoye['Saison'] = df_nettoye['Date'].apply(get_saison)
df_nettoye['Classement_Dom'], df_nettoye['Classement_Ext'] = 0, 0
for (ligue, saison), df_saison in df_nettoye.groupby(['Div', 'Saison']):
    equipes = pd.unique(df_saison[['HomeTeam', 'AwayTeam']].values.ravel('K'))
    for index, match in df_saison.iterrows():
        matchs_joues = df_saison[df_saison['Date'] < match['Date']]
        classement_journee = {equipe: {'pts': 0, 'bm': 0, 'be': 0} for equipe in equipes}
        for _, p_match in matchs_joues.iterrows():
            ht, at, fthg, ftag = p_match['HomeTeam'], p_match['AwayTeam'], p_match['FTHG'], p_match['FTAG']
            classement_journee[ht]['bm'] += fthg; classement_journee[ht]['be'] += ftag; classement_journee[at]['bm'] += ftag; classement_journee[at]['be'] += fthg
            if p_match['FTR'] == 'H': classement_journee[ht]['pts'] += 3
            elif p_match['FTR'] == 'A': classement_journee[at]['pts'] += 3
            else: classement_journee[ht]['pts'] += 1; classement_journee[at]['pts'] += 1
        df_classement = pd.DataFrame.from_dict(classement_journee, orient='index')
        df_classement['diff'] = df_classement['bm'] - df_classement['be']
        df_classement.sort_values(by=['pts', 'diff', 'bm'], ascending=False, inplace=True)
        df_classement['rang'] = range(1, len(df_classement) + 1)
        df_nettoye.loc[index, 'Classement_Dom'] = df_classement.loc[match['HomeTeam']]['rang']
        df_nettoye.loc[index, 'Classement_Ext'] = df_classement.loc[match['AwayTeam']]['rang']

# --- 3d. Calcul des Super-Indices ---
print("   -> 3d. Calcul des Super-Indices...")
# ... (Copie de la Cellule 6 du Notebook) ...
points_domicile, points_exterieur = [], []
for index, match in df_nettoye.iterrows():
    home_team, away_team, match_date = match['HomeTeam'], match['AwayTeam'], match['Date']
    derniers_matchs_dom = get_derniers_matchs(home_team, match_date, df_nettoye)
    derniers_matchs_ext = get_derniers_matchs(away_team, match_date, df_nettoye)
    pts_dom = 0
    if not derniers_matchs_dom.empty:
        for _, p_match in derniers_matchs_dom.iterrows():
            if p_match['FTR'] == 'H' and p_match['HomeTeam'] == home_team: pts_dom += 3
            elif p_match['FTR'] == 'A' and p_match['AwayTeam'] == home_team: pts_dom += 3
            elif p_match['FTR'] == 'D': pts_dom += 1
    pts_ext = 0
    if not derniers_matchs_ext.empty:
        for _, p_match in derniers_matchs_ext.iterrows():
            if p_match['FTR'] == 'H' and p_match['HomeTeam'] == away_team: pts_ext += 3
            elif p_match['FTR'] == 'A' and p_match['AwayTeam'] == away_team: pts_ext += 3
            elif p_match['FTR'] == 'D': pts_ext += 1
    points_domicile.append(pts_dom); points_exterieur.append(pts_ext)
df_nettoye['Forme_Pts_Dom_5M'] = points_domicile; df_nettoye['Forme_Pts_Ext_5M'] = points_exterieur
df_nettoye['Diff_Classement'] = df_nettoye['Classement_Ext'] - df_nettoye['Classement_Dom']
df_nettoye['Diff_Forme_BM'] = df_nettoye['Forme_BM_Dom_5M'] - df_nettoye['Forme_BM_Ext_5M']
df_nettoye['Diff_Forme_BE'] = df_nettoye['Forme_BE_Dom_5M'] - df_nettoye['Forme_BE_Ext_5M']
df_nettoye['Diff_H2H'] = df_nettoye['H2H_Dom_Wins'] - df_nettoye['H2H_Away_Wins']
print("   -> Calcul des features terminé.")

# --- 4. CHARGER L'IA ET FAIRE LES PRÉDICTIONS ---
print("Étape 4/5 : Chargement de l'IA et génération des prédictions...")
try:
    model = joblib.load(MODEL_FILE)
    le = joblib.load(LABEL_ENCODER_FILE)
    df_final = df_nettoye.dropna(subset=FEATURES_ANALYSTE).copy()
    X = df_final[FEATURES_ANALYSTE]
    if not X.empty:
        probabilites_batch = model.predict_proba(X)
        classes = le.classes_.tolist()
        df_final['Pred_H'] = probabilites_batch[:, classes.index('H')]
        df_final['Pred_D'] = probabilites_batch[:, classes.index('D')]
        df_final['Pred_A'] = probabilites_batch[:, classes.index('A')]
        # On utilise l'index pour fusionner, car 'ID Match' peut ne pas être unique sur l'ensemble
        df_nettoye = df_nettoye.merge(df_final[['Pred_H', 'Pred_D', 'Pred_A']], left_index=True, right_index=True, how='left')
except FileNotFoundError:
    print(f"   -> Avertissement : {MODEL_FILE} ou {LABEL_ENCODER_FILE} non trouvé. Les prédictions seront ignorées.")
except Exception as e:
    print(f"   -> Une erreur est survenue lors de la prédiction : {e}")

# --- 5. SAUVEGARDER LA BASE DE DONNÉES MASTER ---
print("Étape 5/5 : Sauvegarde de la base de données maître...")
df_nettoye.to_csv(MASTER_DATABASE_FILE, index=False)

print("\n🎉 Mise à jour complète terminée ! Votre fichier 'master_database.csv' est prêt.")