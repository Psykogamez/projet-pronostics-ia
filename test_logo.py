import streamlit as st
import requests

st.set_page_config(page_title="Test Logo", layout="centered")
st.title("🔬 Laboratoire de Test des Logos")
st.write("On va tester 3 méthodes pour afficher le logo de la Ligue 1.")

# L'URL que tu as trouvée
LIGUE1_LOGO_URL = "https://r2.thesportsdb.com/images/media/league/badge/9f7z9d1742983155.png/small"

st.markdown("---")

# --- Méthode 1 : Lien direct ---
st.header("Méthode 1 : Lien direct")
st.write("On donne directement ton URL à Streamlit :")
try:
    st.image(LIGUE1_LOGO_URL, width=100)
    st.caption(LIGUE1_LOGO_URL)
    st.success("Affichage réussi !")
except Exception as e:
    st.error(f"Échec de l'affichage direct. Erreur : {e}")


st.markdown("---")

# --- Méthode 2 : On télécharge l'image d'abord ---
st.header("Méthode 2 : On télécharge l'image d'abord")
st.write("Notre application télécharge le contenu de l'image avant de l'afficher :")

@st.cache_data
def get_image(url):
    try:
        # On simule un navigateur pour éviter les blocages
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36'}
        response = requests.get(url, headers=headers)
        response.raise_for_status() # Lève une erreur si le statut n'est pas 200 (OK)
        return response.content
    except requests.exceptions.RequestException as e:
        st.error(f"Le téléchargement a échoué. Erreur : {e}")
        return None

logo_data = get_image(LIGUE1_LOGO_URL)
if logo_data:
    st.image(logo_data, width=100)
    st.success("Affichage de l'image téléchargée réussi !")
else:
    st.warning("Impossible d'afficher l'image téléchargée.")

st.markdown("---")

# --- Méthode 3 : L'ancienne astuce /preview ---
st.header("Méthode 3 : L'ancienne astuce /preview")
st.write("On essaie la première méthode qui fonctionnait pour les logos d'équipe :")
try:
    url_preview = "https://www.thesportsdb.com/images/media/league/badge/8tat2m1599332491.png" # Un ancien lien valide
    st.image(url_preview + "/preview", width=100)
    st.caption(url_preview + "/preview")
    st.success("Affichage avec /preview réussi !")
except Exception as e:
    st.error(f"Échec de l'affichage avec /preview. Erreur : {e}")