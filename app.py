# app.py
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime, timedelta

# --------------------------
# Connexion à la base PostgreSQL
# --------------------------
NEON_DB_URL = "postgresql://neondb_owner:npg_ohTye9F2Vcsv@ep-gentle-hat-aglcbrry-pooler.c-2.eu-central-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
engine = create_engine(NEON_DB_URL)

# --------------------------
# Récupérer les symboles existants
# --------------------------
symbols_query = "SELECT DISTINCT symbol FROM historique"
symbols = pd.read_sql(symbols_query, engine)['symbol'].tolist()

# --------------------------
# Interface utilisateur
# --------------------------
st.title("📈 Dashboard : Évolution des actions")

# Filtre symbole
selected_symbol = st.selectbox("Choisir l'entreprise", ["Toutes"] + symbols)

# Filtre période
period = st.selectbox("Choisir la période", ["Depuis 01/01/2024", "Depuis 1 an", "Depuis 1 mois", "Depuis 1 semaine"])

# --------------------------
# Calcul de la date de départ
# --------------------------
today = datetime.today()

if period == "Depuis 01/01/2024":
    start_date = datetime(2024, 1, 1)
elif period == "Depuis 1 an":
    start_date = today - timedelta(days=365)
elif period == "Depuis 1 mois":
    start_date = today - timedelta(days=30)
elif period == "Depuis 1 semaine":
    start_date = today - timedelta(days=7)
else:
    start_date = datetime(2024, 1, 1)

# --------------------------
# Récupérer les données depuis PostgreSQL
# --------------------------
query = f"""
SELECT symbol, date, cours
FROM historique
WHERE date >= '{start_date.strftime('%Y-%m-%d')}'
"""
if selected_symbol != "Toutes":
    query += f" AND symbol = '{selected_symbol}'"

df = pd.read_sql(query, engine)

if df.empty:
    st.warning("⚠️ Aucune donnée disponible pour ce filtre.")
else:
    # Calcul de l'évolution en %
    evolutions = []
    grouped = df.groupby("symbol")
    
    for sym, group in grouped:
        group_sorted = group.sort_values("date")
        first_price = group_sorted.iloc[0]["cours"]
        last_price = group_sorted.iloc[-1]["cours"]
        pct_change = ((last_price - first_price) / first_price) * 100
        evolutions.append({
            "symbol": sym,
            "Cours début": first_price,
            "Cours fin": last_price,
            "Évolution (%)": round(pct_change, 2)
        })
    
    evol_df = pd.DataFrame(evolutions).sort_values("Évolution (%)", ascending=True)
    
    st.subheader(f"Évolution des actions ({period})")
    st.dataframe(evol_df)

    # Graphique de l'évolution si une seule entreprise est sélectionnée
    if selected_symbol != "Toutes":
        st.line_chart(df.set_index("date")["cours"])
