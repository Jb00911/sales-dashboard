import streamlit as st
import pandas as pd
import os

POSSIBLE_NAMES = [
    "Sample - Superstore.xls",
    "Sample - Superstore.xlsx",
    "superstore.xls",
    "superstore.xlsx",
    "Superstore.xls",
    "Superstore.xlsx",
]

@st.cache_data(show_spinner="Loading dataset…")
def load_data() -> pd.DataFrame:
    # Try local files first
    for name in POSSIBLE_NAMES:
        if os.path.isfile(name):
            df = pd.read_excel(name, engine="xlrd" if name.endswith(".xls") else "openpyxl")
            df = _clean(df)
            return df

    # Try kagglehub
    try:
        import kagglehub
        path = kagglehub.dataset_download("vivek468/superstore-dataset-final")
        for root, _, files in os.walk(path):
            for f in files:
                if f.endswith((".xls", ".xlsx", ".csv")):
                    fp = os.path.join(root, f)
                    df = pd.read_csv(fp, encoding="latin1") if f.endswith(".csv") else pd.read_excel(fp)
                    df = _clean(df)
                    return df
    except Exception:
        pass

    st.error(
        "Dataset not found. Please download **Sample - Superstore.xls** from "
        "[Kaggle](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) "
        "and place it in the same folder as `app.py`."
    )
    st.stop()


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = df.columns.str.strip()
    df["Order Date"]  = pd.to_datetime(df["Order Date"],  dayfirst=False, errors="coerce")
    df["Ship Date"]   = pd.to_datetime(df["Ship Date"],   dayfirst=False, errors="coerce")
    df = df.dropna(subset=["Order Date"])
    df["Year"]        = df["Order Date"].dt.year
    df["Month"]       = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    df["Sales"]       = pd.to_numeric(df["Sales"],    errors="coerce").fillna(0)
    df["Profit"]      = pd.to_numeric(df["Profit"],   errors="coerce").fillna(0)
    df["Quantity"]    = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0)
    df["Discount"]    = pd.to_numeric(df["Discount"], errors="coerce").fillna(0)
    df["Profit Margin"] = (df["Profit"] / df["Sales"].replace(0, 1)) * 100
    return df
