import os

import pandas as pd
import psycopg2
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="UFC Dashboard", layout="wide")


@st.cache_resource
def get_connection():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )
    conn.autocommit = True
    return conn


@st.cache_data(ttl=60)
def load_fighters() -> pd.DataFrame:
    conn = get_connection()
    return pd.read_sql("SELECT * FROM fighters", conn)


@st.cache_data(ttl=60)
def load_fights() -> pd.DataFrame:
    conn = get_connection()
    return pd.read_sql("SELECT * FROM fights", conn)


# ── Data ─────────────────────────────────────────────────────────────────────
try:
    fighters = load_fighters()
    fights = load_fights()
except Exception as e:
    st.error(f"Could not connect to database: {e}")
    st.stop()

# ── Header ───────────────────────────────────────────────────────────────────
st.title("UFC Fighter & Fight Dashboard")

# ── Top-level KPIs ───────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Fighters", len(fighters))
col2.metric("Total Fights", len(fights))
col3.metric("Title Bouts", int(fights["title_bout"].fillna(False).sum()))
col4.metric(
    "Avg. Fighter Height (in)",
    f"{fighters['height_in'].mean():.1f}" if fighters["height_in"].notna().any() else "N/A",
)

st.divider()

# ── Fighters section ─────────────────────────────────────────────────────────
st.header("Fighters")

left, right = st.columns(2)

with left:
    st.subheader("Stance breakdown")
    stance_counts = (
        fighters["stance"]
        .dropna()
        .value_counts()
        .reset_index()
    )
    st.bar_chart(stance_counts.set_index("stance"))

with right:
    st.subheader("Height distribution (inches)")
    height_data = fighters["height_in"].dropna()
    st.bar_chart(height_data.value_counts().sort_index())

left2, right2 = st.columns(2)

with left2:
    st.subheader("Weight distribution (lbs)")
    weight_data = fighters["weight_lbs"].dropna()
    st.bar_chart(weight_data.value_counts().sort_index())

with right2:
    st.subheader("Reach distribution (inches)")
    reach_data = fighters["reach_in"].dropna()
    st.bar_chart(reach_data.value_counts().sort_index())

st.divider()

# ── Fights section ────────────────────────────────────────────────────────────
st.header("Fights")

# Fights over time
fights["date"] = pd.to_datetime(fights["date"], errors="coerce")
fights_by_year = (
    fights.dropna(subset=["date"])
    .assign(year=lambda df: df["date"].dt.year)
    .groupby("year")
    .size()
    .reset_index(name="fights")
    .set_index("year")
)

st.subheader("Fights per year")
st.bar_chart(fights_by_year)

# Top winners
st.subheader("Top 20 fighters by wins")
top_winners = (
    fights["winner"]
    .dropna()
    .value_counts()
    .head(20)
    .reset_index()
    .rename(columns={"winner": "fighter", "count": "wins"})
)
st.bar_chart(top_winners.set_index("fighter"))

st.divider()

# ── Raw data explorer ─────────────────────────────────────────────────────────
st.header("Raw data explorer")

tab1, tab2 = st.tabs(["Fighters", "Fights"])

with tab1:
    search = st.text_input("Search fighter name", key="fighter_search")
    display_fighters = fighters
    if search:
        display_fighters = fighters[
            fighters["fighter_name"].str.contains(search, case=False, na=False)
        ]
    st.dataframe(display_fighters, use_container_width=True)

with tab2:
    title_only = st.checkbox("Title bouts only")
    display_fights = fights[fights["title_bout"]] if title_only else fights
    st.dataframe(display_fights, use_container_width=True)
