import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

COLORS = {
    "primary": "#00d4ff",
    "success": "#10b981",
    "warning": "#f59e0b",
    "danger":  "#ef4444",
    "purple":  "#7c3aed",
    "bg":      "#1c2333",
    "border":  "#2a2f3e",
    "text":    "#e2e8f0",
    "muted":   "#8892a4",
}

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=COLORS["text"], family="Inter, sans-serif"),
    margin=dict(l=20, r=20, t=40, b=20),
    xaxis=dict(gridcolor=COLORS["border"], showgrid=True),
    yaxis=dict(gridcolor=COLORS["border"], showgrid=True),
)

CAT_COLORS = [COLORS["primary"], COLORS["success"], COLORS["purple"],
              COLORS["warning"], COLORS["danger"], "#f97316", "#ec4899"]


def render_analysis(df: pd.DataFrame):
    if df.empty:
        st.warning("No data matches current filters.")
        return

    # ── Sales by Region ───────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Sales & Profit by Region</div>', unsafe_allow_html=True)
    region = df.groupby("Region", as_index=False).agg(
        Sales=("Sales", "sum"), Profit=("Profit", "sum")
    )
    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(
            region, x="Region", y="Sales",
            color="Region", color_discrete_sequence=CAT_COLORS,
            labels={"Sales": "Revenue ($)"},
        )
        fig.update_layout(**PLOTLY_LAYOUT, title="Revenue by region", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig2 = px.bar(
            region, x="Region", y="Profit",
            color="Region", color_discrete_sequence=CAT_COLORS,
            labels={"Profit": "Profit ($)"},
        )
        fig2.update_layout(**PLOTLY_LAYOUT, title="Profit by region", showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    # ── Category & Sub-Category ───────────────────────────────────────────────
    st.markdown('<div class="section-title">Category Breakdown</div>', unsafe_allow_html=True)
    col3, col4 = st.columns(2)

    with col3:
        cat = df.groupby("Category", as_index=False)["Sales"].sum()
        fig3 = px.pie(
            cat, names="Category", values="Sales",
            color_discrete_sequence=CAT_COLORS,
            hole=0.45,
        )
        fig3.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color=COLORS["text"]),
            margin=dict(l=10, r=10, t=40, b=10),
            title="Revenue split by category",
        )
        fig3.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        subcat = (
            df.groupby("Sub-Category", as_index=False)
            .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
            .sort_values("Sales", ascending=True)
            .tail(12)
        )
        fig4 = go.Figure()
        fig4.add_trace(go.Bar(
            y=subcat["Sub-Category"], x=subcat["Sales"],
            name="Revenue", orientation="h",
            marker_color=COLORS["primary"], opacity=0.85,
        ))
        fig4.add_trace(go.Bar(
            y=subcat["Sub-Category"], x=subcat["Profit"],
            name="Profit", orientation="h",
            marker_color=COLORS["success"], opacity=0.85,
        ))
        fig4.update_layout(
            **PLOTLY_LAYOUT, barmode="overlay",
            title="Revenue vs Profit by sub-category",
            legend=dict(orientation="h", y=1.1),
        )
        st.plotly_chart(fig4, use_container_width=True)

    # ── Discount vs Profit scatter ────────────────────────────────────────────
    st.markdown('<div class="section-title">Discount Impact on Profit</div>', unsafe_allow_html=True)
    sample = df.sample(min(len(df), 800), random_state=42)
    fig5 = px.scatter(
        sample, x="Discount", y="Profit",
        color="Category", size="Sales",
        color_discrete_sequence=CAT_COLORS,
        labels={"Discount": "Discount rate", "Profit": "Profit ($)"},
        opacity=0.7,
    )
    fig5.update_layout(**PLOTLY_LAYOUT, title="Does higher discount = lower profit?")
    fig5.add_hline(y=0, line_dash="dash", line_color=COLORS["danger"], line_width=1)
    st.plotly_chart(fig5, use_container_width=True)

    # ── Segment Performance ───────────────────────────────────────────────────
    st.markdown('<div class="section-title">Segment Performance</div>', unsafe_allow_html=True)
    seg = df.groupby(["Segment", "Category"], as_index=False)["Sales"].sum()
    fig6 = px.bar(
        seg, x="Segment", y="Sales", color="Category",
        color_discrete_sequence=CAT_COLORS,
        barmode="group",
        labels={"Sales": "Revenue ($)"},
    )
    fig6.update_layout(**PLOTLY_LAYOUT, title="Revenue by segment and category")
    st.plotly_chart(fig6, use_container_width=True)

    # ── Top 10 Products table ─────────────────────────────────────────────────
    st.markdown('<div class="section-title">Top 10 Products by Revenue</div>', unsafe_allow_html=True)
    top_prod = (
        df.groupby("Product Name", as_index=False)
        .agg(Revenue=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
        .sort_values("Revenue", ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    top_prod.index = top_prod.index + 1
    top_prod["Revenue"] = top_prod["Revenue"].map("${:,.0f}".format)
    top_prod["Profit"]  = top_prod["Profit"].map("${:,.0f}".format)
    st.dataframe(top_prod, use_container_width=True, height=380)
