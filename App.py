import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="Gestion Agricole Pro", layout="wide")
st.title("🌾 Gestion de Stock Agricole + Clients + Remises")

# Initialisation
if "stock" not in st.session_state:
    st.session_state.stock = pd.DataFrame(columns=["Nom", "Quantité", "Date Production", "Date Expiration"])
if "clients" not in st.session_state:
    st.session_state.clients = pd.DataFrame(columns=["Client", "Remise (%)"])

# Ajout client
with st.expander("👥 Ajouter un client"):
    with st.form("ajout_client"):
        client_nom = st.text_input("Nom du client")
        remise = st.slider("Remise (%)", 0, 50, 10)
        submit_client = st.form_submit_button("Ajouter client")
        if submit_client:
            nouveau_client = pd.DataFrame([[client_nom, remise]], columns=st.session_state.clients.columns)
            st.session_state.clients = pd.concat([st.session_state.clients, nouveau_client], ignore_index=True)
            st.success(f"Client {client_nom} ajouté avec {remise}% de remise")

# Ajout produit
with st.expander("📦 Ajouter un produit au stock"):
    with st.form("ajout_produit"):
        nom = st.text_input("Nom du produit")
        quantite = st.number_input("Quantité", min_value=1)
        date_prod = st.date_input("Date de production", value=datetime.today())
        date_exp = st.date_input("Date d'expiration", value=datetime.today() + timedelta(days=30))
        submit = st.form_submit_button("Ajouter au stock")
        if submit:
            nouveau = pd.DataFrame([[nom, quantite, date_prod, date_exp]], columns=st.session_state.stock.columns)
            st.session_state.stock = pd.concat([st.session_state.stock, nouveau], ignore_index=True)
            st.success(f"{nom} ajouté avec succès !")

# Tri FIFO
stock_fifo = st.session_state.stock.sort_values(by="Date Production")

# Sélection client
st.subheader("🧑‍🌾 Sélectionner un client pour appliquer la remise")
client_choisi = st.selectbox("Client", options=st.session_state.clients["Client"])
remise_client = st.session_state.clients.loc[st.session_state.clients["Client"] == client_choisi, "Remise (%)"].values[0]

# Affichage stock avec remise
st.subheader(f"📋 Stock actuel (FIFO) - Remise {remise_client}% pour {client_choisi}")
for i, row in stock_fifo.iterrows():
    jours_restants = (row["Date Expiration"] - datetime.today().date()).days
    couleur = "red" if jours_restants < 10 else "black"
    alerte = "🔔" if jours_restants < 10 else ""
    prix_base = 100  # Exemple de prix fictif
    prix_remise = prix_base * (1 - remise_client / 100)
    st.markdown(f"<span style='color:{couleur}; font-weight:bold'>{row['Nom']} ({row['Quantité']} unités) - Expire dans {jours_restants} jours {alerte} - Prix après remise: {prix_remise:.2f} MAD</span>", unsafe_allow_html=True)

# Alerte sonore
if any((stock_fifo["Date Expiration"] - datetime.today().date()).dt.days < 10):
    st.audio("assets/beep.wav", format="audio/wav")
