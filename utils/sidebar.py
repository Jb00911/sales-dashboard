import streamlit as st
import pandas as pd


def render_sidebar(df: pd.DataFrame) -> dict:
    st.sidebar.markdown("## Filters")
    st.sidebar.markdown("---")

    # Year range
    min_year = int(df["Order Date"].dt.year.min())
    max_year = int(df["Order Date"].dt.year.max())
    year_range = st.sidebar.slider(
        "Year range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year),
    )

    st.sidebar.markdown("---")

    # Region
    all_regions = sorted(df["Region"].dropna().unique().tolist())
    regions = st.sidebar.multiselect(
        "Region",
        options=all_regions,
        default=[],
        placeholder="All regions",
    )

    # Category
    all_cats = sorted(df["Category"].dropna().unique().tolist())
    categories = st.sidebar.multiselect(
        "Category",
        options=all_cats,
        default=[],
        placeholder="All categories",
    )

    # Segment
    all_segs = sorted(df["Segment"].dropna().unique().tolist())
    segments = st.sidebar.multiselect(
        "Segment",
        options=all_segs,
        default=[],
        placeholder="All segments",
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "<p style='color:#4a5568;font-size:0.75rem;text-align:center;'>"
        "Jibran Shahid · Data Science Portfolio<br>"
        "<a href='https://jb00911.github.io/jibranshahid.github.io' style='color:#00d4ff;'>Visit Portfolio →</a>"
        "</p>",
        unsafe_allow_html=True,
    )

    return {
        "year_range": year_range,
        "regions":    regions,
        "categories": categories,
        "segments":   segments,
    }
