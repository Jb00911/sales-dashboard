"""
========================================================
  Sales Forecasting Dashboard
  Author : Jibran Shahid
  Run    : streamlit run app.py
========================================================
"""

import streamlit as st

st.set_page_config(
    page_title="Sales Dashboard · Jibran Shahid",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

from utils.data_loader import load_data
from utils.sidebar     import render_sidebar
from pages.overview    import render_overview
from pages.analysis    import render_analysis
from pages.forecast    import render_forecast

# ── Custom CSS
st.markdown("""
<style>
    /* Main bg */
    .stApp { background-color: #0f1117; }
/* Sidebar background */
    [data-testid="stSidebar"] { background-color: #161b27 !important; border-right: 1px solid #2a2f3e; }
    /* All sidebar text forced light */
    [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
    /* Sidebar labels in accent color */
    [data-testid="stSidebar"] label { color: #00d4ff !important; font-size: 0.82rem !important; letter-spacing: 0.06em; }
    /* Multiselect tags */
    [data-testid="stSidebar"] [data-baseweb="tag"] { background-color: #1e3a5f !important; }
    [data-testid="stSidebar"] [data-baseweb="tag"] span { color: #00d4ff !important; }
    /* Input boxes */
    [data-testid="stSidebar"] [data-baseweb="select"] > div { background-color: #1c2333 !important; border-color: #2a2f3e !important; }
    /* Sidebar headings */
    [data-testid="stSidebar"] h2 { color: #00d4ff !important; }
    /* Dividers */
    [data-testid="stSidebar"] hr { border-color: #2a2f3e !important; }    /* KPI cards */
    .kpi-card {
        background: #1c2333;
        border: 1px solid #2a2f3e;
        border-radius: 12px;
        padding: 1.4rem 1.6rem;
        text-align: center;
    }
    .kpi-value { font-size: 2rem; font-weight: 700; color: #00d4ff; margin: 0; }
    .kpi-label { font-size: 0.8rem; color: #8892a4; text-transform: uppercase; letter-spacing: 0.08em; margin: 0; }
    .kpi-delta { font-size: 0.85rem; margin-top: 0.3rem; }
    .delta-up   { color: #10b981; }
    .delta-down { color: #ef4444; }
    /* Section headers */
    .section-title {
        font-size: 1.1rem; font-weight: 600; color: #e2e8f0;
        border-left: 3px solid #00d4ff;
        padding-left: 0.75rem; margin: 1.5rem 0 1rem 0;
    }
    /* Page nav pills */
    div[data-testid="stHorizontalBlock"] button {
        border-radius: 20px !important;
    }
    /* Hide default Streamlit footer */
    footer { visibility: hidden; }
    #MainMenu { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Load data 
df_raw = load_data()

# ── Sidebar filters 
filters = render_sidebar(df_raw)

# ── Apply filters 
df = df_raw.copy()
df = df[df["Order Date"].dt.year.between(filters["year_range"][0], filters["year_range"][1])]
if filters["regions"]:
    df = df[df["Region"].isin(filters["regions"])]
if filters["categories"]:
    df = df[df["Category"].isin(filters["categories"])]
if filters["segments"]:
    df = df[df["Segment"].isin(filters["segments"])]

# ── Page navigation 
st.markdown("## 📊 Sales Forecasting Dashboard")
st.markdown("<p style='color:#8892a4;margin-top:-0.5rem;margin-bottom:1.5rem;'>Superstore · 2014–2017 · Interactive Analytics & Forecasting</p>", unsafe_allow_html=True)

page = st.radio(
    label="Navigate",
    options=["Overview", "Analysis", "Forecast"],
    horizontal=True,
    label_visibility="collapsed",
)

st.markdown("---")

if page == "Overview":
    render_overview(df)
elif page == "Analysis":
    render_analysis(df)
elif page == "Forecast":
    render_forecast(df)

# ── Footer 
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#4a5568;font-size:0.78rem;'>"
    "Built by <strong style='color:#00d4ff'>Jibran Shahid</strong> · "
    "<a href='https://jb00911.github.io/jibranshahid.github.io' style='color:#00d4ff'>Portfolio</a>"
    "</p>",
    unsafe_allow_html=True
)
