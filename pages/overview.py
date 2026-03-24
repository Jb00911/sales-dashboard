import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

COLORS = {
    "primary":  "#00d4ff",
    "success":  "#10b981",
    "warning":  "#f59e0b",
    "danger":   "#ef4444",
    "purple":   "#7c3aed",
    "bg":       "#1c2333",
    "border":   "#2a2f3e",
    "text":     "#e2e8f0",
    "muted":    "#8892a4",
}

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=COLORS["text"], family="Inter, sans-serif"),
    margin=dict(l=20, r=20, t=40, b=20),
    xaxis=dict(gridcolor=COLORS["border"], showgrid=True),
    yaxis=dict(gridcolor=COLORS["border"], showgrid=True),
)


def _kpi(label: str, value: str, delta: str = "", delta_up: bool = True):
    delta_class = "delta-up" if delta_up else "delta-down"
    delta_icon  = "▲" if delta_up else "▼"
    delta_html  = f'<p class="kpi-delta {delta_class}">{delta_icon} {delta}</p>' if delta else ""
    return f"""
    <div class="kpi-card">
        <p class="kpi-label">{label}</p>
        <p class="kpi-value">{value}</p>
        {delta_html}
    </div>
    """


def render_overview(df: pd.DataFrame):
    if df.empty:
        st.warning("No data matches current filters.")
        return

    total_sales   = df["Sales"].sum()
    total_profit  = df["Profit"].sum()
    total_orders  = df["Order ID"].nunique()
    avg_margin    = df["Profit Margin"].mean()
    total_qty     = int(df["Quantity"].sum())

    # ── KPI Row ───────────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Key Performance Indicators</div>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.markdown(_kpi("Total Revenue",  f"${total_sales:,.0f}",  "vs prior period"), unsafe_allow_html=True)
    c2.markdown(_kpi("Total Profit",   f"${total_profit:,.0f}", "net earnings"),     unsafe_allow_html=True)
    c3.markdown(_kpi("Total Orders",   f"{total_orders:,}",     "unique orders"),    unsafe_allow_html=True)
    c4.markdown(_kpi("Avg Margin",     f"{avg_margin:.1f}%",    "profit margin",     delta_up=avg_margin > 0), unsafe_allow_html=True)
    c5.markdown(_kpi("Units Sold",     f"{total_qty:,}",        "total quantity"),   unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Monthly Revenue Trend ─────────────────────────────────────────────────
    st.markdown('<div class="section-title">Monthly Revenue & Profit Trend</div>', unsafe_allow_html=True)
    monthly = (
        df.groupby("Month", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Month")
    )
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly["Month"], y=monthly["Sales"],
        name="Revenue", mode="lines+markers",
        line=dict(color=COLORS["primary"], width=2.5),
        fill="tozeroy", fillcolor="rgba(0,212,255,0.07)",
    ))
    fig.add_trace(go.Scatter(
        x=monthly["Month"], y=monthly["Profit"],
        name="Profit", mode="lines+markers",
        line=dict(color=COLORS["success"], width=2),
    ))
    fig.update_layout(**PLOTLY_LAYOUT, title="Monthly Revenue vs Profit", legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig, use_container_width=True)

    # ── Sales by Year ─────────────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-title">Annual Revenue</div>', unsafe_allow_html=True)
        yearly = df.groupby("Year", as_index=False)["Sales"].sum()
        fig2 = px.bar(
            yearly, x="Year", y="Sales",
            color="Sales", color_continuous_scale=["#0f3460", COLORS["primary"]],
            labels={"Sales": "Revenue ($)"},
        )
        fig2.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False)
        fig2.update_traces(marker_line_width=0)
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Revenue by Ship Mode</div>', unsafe_allow_html=True)
        ship = df.groupby("Ship Mode", as_index=False)["Sales"].sum().sort_values("Sales", ascending=True)
        fig3 = px.bar(
            ship, x="Sales", y="Ship Mode", orientation="h",
            color="Sales", color_continuous_scale=["#0f3460", COLORS["purple"]],
            labels={"Sales": "Revenue ($)"},
        )
        fig3.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False)
        fig3.update_traces(marker_line_width=0)
        st.plotly_chart(fig3, use_container_width=True)

    # ── Top 10 States ─────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">Top 10 States by Revenue</div>', unsafe_allow_html=True)
    top_states = (
        df.groupby("State", as_index=False)["Sales"]
        .sum().sort_values("Sales", ascending=False).head(10)
    )
    fig4 = px.bar(
        top_states, x="Sales", y="State", orientation="h",
        color="Sales", color_continuous_scale=["#0f3460", COLORS["primary"]],
        labels={"Sales": "Revenue ($)"},
    )
    fig4.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False, height=380)
    fig4.update_traces(marker_line_width=0)
    st.plotly_chart(fig4, use_container_width=True)
