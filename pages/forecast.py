import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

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


@st.cache_data(show_spinner="Training Prophet model…")
def run_prophet(monthly_sales_json: str, periods: int):
    from prophet import Prophet
    import pandas as pd

    monthly = pd.read_json(monthly_sales_json)
    monthly.columns = ["ds", "y"]
    monthly["ds"] = pd.to_datetime(monthly["ds"])

    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=False,
        daily_seasonality=False,
        changepoint_prior_scale=0.15,
        seasonality_prior_scale=10,
        interval_width=0.95,
    )
    model.fit(monthly)
    future   = model.make_future_dataframe(periods=periods, freq="MS")
    forecast = model.predict(future)
    components = model.predict(future)
    return forecast.to_json(), components.to_json()


def render_forecast(df: pd.DataFrame):
    if df.empty:
        st.warning("No data matches current filters.")
        return

    st.markdown('<div class="section-title">Sales Forecasting with Prophet</div>', unsafe_allow_html=True)

    # Controls
    col_a, col_b, col_c = st.columns([2, 2, 1])
    with col_a:
        periods = st.slider("Forecast horizon (months)", min_value=3, max_value=24, value=12, step=3)
    with col_b:
        forecast_cat = st.selectbox(
            "Forecast for",
            options=["All Categories"] + sorted(df["Category"].unique().tolist()),
        )
    with col_c:
        st.markdown("<br>", unsafe_allow_html=True)
        run_btn = st.button("Run Forecast", type="primary", use_container_width=True)

    # Prepare monthly data
    if forecast_cat != "All Categories":
        df_fc = df[df["Category"] == forecast_cat]
    else:
        df_fc = df

    monthly = (
        df_fc.groupby("Month", as_index=False)["Sales"]
        .sum()
        .rename(columns={"Month": "ds", "Sales": "y"})
        .sort_values("ds")
    )

    if len(monthly) < 6:
        st.warning("Not enough data points for forecasting. Try removing some filters.")
        return

    # ── Run Prophet 
    with st.spinner("Training forecast model…"):
        fc_json, comp_json = run_prophet(monthly.to_json(), periods)

    import pandas as pd
    forecast   = pd.read_json(fc_json)
    forecast["ds"] = pd.to_datetime(forecast["ds"])
    monthly["ds"]  = pd.to_datetime(monthly["ds"])

    cutoff     = monthly["ds"].max()
    hist_fc    = forecast[forecast["ds"] <= cutoff]
    future_fc  = forecast[forecast["ds"] >  cutoff]

    # ── Forecast Chart 
    fig = go.Figure()

    # Confidence band (future)
    fig.add_trace(go.Scatter(
        x=pd.concat([future_fc["ds"], future_fc["ds"][::-1]]),
        y=pd.concat([future_fc["yhat_upper"], future_fc["yhat_lower"][::-1]]),
        fill="toself", fillcolor="rgba(0,212,255,0.12)",
        line=dict(color="rgba(0,0,0,0)"),
        name="95% confidence band",
        showlegend=True,
    ))

    # Historical confidence band
    fig.add_trace(go.Scatter(
        x=pd.concat([hist_fc["ds"], hist_fc["ds"][::-1]]),
        y=pd.concat([hist_fc["yhat_upper"], hist_fc["yhat_lower"][::-1]]),
        fill="toself", fillcolor="rgba(255,255,255,0.04)",
        line=dict(color="rgba(0,0,0,0)"),
        name="Historical confidence",
        showlegend=True,
    ))

    # Actual sales
    fig.add_trace(go.Scatter(
        x=monthly["ds"], y=monthly["y"],
        mode="lines+markers",
        name="Actual sales",
        line=dict(color=COLORS["success"], width=2.5),
        marker=dict(size=5),
    ))

    # Forecast line (historical fit)
    fig.add_trace(go.Scatter(
        x=hist_fc["ds"], y=hist_fc["yhat"],
        mode="lines", name="Model fit",
        line=dict(color=COLORS["primary"], width=1.5, dash="dot"),
    ))

    # Forecast line (future)
    fig.add_trace(go.Scatter(
        x=future_fc["ds"], y=future_fc["yhat"],
        mode="lines+markers", name=f"Forecast (+{periods} months)",
        line=dict(color=COLORS["warning"], width=2.5),
        marker=dict(size=6, symbol="diamond"),
    ))

    # Vertical cutoff line
    cutoff_str = cutoff.strftime("%Y-%m-%d")
    fig.add_shape(
        type="line",
        x0=cutoff_str, x1=cutoff_str,
        y0=0, y1=1,
        xref="x", yref="paper",
        line=dict(color=COLORS["muted"], width=1, dash="dash"),
    )
    fig.add_annotation(
        x=cutoff_str, y=0.97,
        xref="x", yref="paper",
        text="Forecast starts",
        showarrow=False,
        xanchor="left",
        font=dict(color=COLORS["muted"], size=11),
    )
    fig.add_annotation(
        x=cutoff_str, y=0.97,
        xref="x", yref="paper",
        text="Forecast starts",
        showarrow=False,
        xanchor="left",
        font=dict(color=COLORS["muted"], size=11),
    )

    fig.update_layout(
        **PLOTLY_LAYOUT,
        title=f"Sales forecast — {forecast_cat} · Next {periods} months",
        xaxis_title="Date",
        yaxis_title="Monthly Sales ($)",
        legend=dict(orientation="h", y=1.12),
        height=480,
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Forecast Summary Table 
    st.markdown('<div class="section-title">Forecast Summary</div>', unsafe_allow_html=True)
    summary = future_fc[["ds", "yhat", "yhat_lower", "yhat_upper"]].copy()
    summary.columns = ["Month", "Forecast ($)", "Lower bound ($)", "Upper bound ($)"]
    summary["Month"]          = summary["Month"].dt.strftime("%b %Y")
    summary["Forecast ($)"]   = summary["Forecast ($)"].map("${:,.0f}".format)
    summary["Lower bound ($)"] = summary["Lower bound ($)"].map("${:,.0f}".format)
    summary["Upper bound ($)"] = summary["Upper bound ($)"].map("${:,.0f}".format)
    st.dataframe(summary.reset_index(drop=True), use_container_width=True, height=400)

    # ── Seasonality Decomposition 
    st.markdown('<div class="section-title">Seasonality Components</div>', unsafe_allow_html=True)
    components = pd.read_json(comp_json)
    components["ds"] = pd.to_datetime(components["ds"])
    hist_comp  = components[components["ds"] <= cutoff].copy()

    col1, col2 = st.columns(2)

    with col1:
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=hist_comp["ds"], y=hist_comp["trend"],
            mode="lines", name="Trend",
            line=dict(color=COLORS["primary"], width=2),
            fill="tozeroy", fillcolor="rgba(0,212,255,0.07)",
        ))
        fig_trend.update_layout(**PLOTLY_LAYOUT, title="Underlying trend")
        st.plotly_chart(fig_trend, use_container_width=True)

    with col2:
        if "yearly" in hist_comp.columns:
            yearly_season = (
                hist_comp.assign(month=hist_comp["ds"].dt.month)
                .groupby("month")["yearly"].mean()
                .reset_index()
            )
            month_labels = ["Jan","Feb","Mar","Apr","May","Jun",
                            "Jul","Aug","Sep","Oct","Nov","Dec"]
            yearly_season["month_name"] = yearly_season["month"].apply(lambda x: month_labels[x-1])

            fig_season = px.bar(
                yearly_season, x="month_name", y="yearly",
                color="yearly",
                color_continuous_scale=["#ef4444", "#f59e0b", "#10b981"],
                labels={"yearly": "Seasonal effect", "month_name": "Month"},
            )
            fig_season.update_layout(**PLOTLY_LAYOUT, title="Yearly seasonality", coloraxis_showscale=False)
            st.plotly_chart(fig_season, use_container_width=True)

    # ── Insight callout 
    total_forecast = future_fc["yhat"].sum()
    total_actual   = monthly["y"].sum()
    growth_pct     = ((future_fc["yhat"].mean() - monthly["y"].mean()) / monthly["y"].mean()) * 100

    st.markdown(f"""
    <div style="background:#1c2333;border:1px solid #2a2f3e;border-left:4px solid #00d4ff;
                border-radius:8px;padding:1.2rem 1.5rem;margin-top:1rem;">
        <p style="color:#e2e8f0;margin:0;font-size:0.95rem;">
            <strong style="color:#00d4ff">Forecast insight</strong> —
            Over the next <strong>{periods} months</strong>, the model predicts total sales of
            <strong style="color:#10b981">${total_forecast:,.0f}</strong>,
            with an average monthly growth of
            <strong style="color:#{'10b981' if growth_pct >= 0 else 'ef4444'}">{growth_pct:+.1f}%</strong>
            compared to the historical average.
        </p>
    </div>
    """, unsafe_allow_html=True)
