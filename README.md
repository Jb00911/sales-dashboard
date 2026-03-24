# 📊 Sales Forecasting Dashboard

![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![Prophet](https://img.shields.io/badge/Prophet-1.1+-0066CC?style=flat)
![Plotly](https://img.shields.io/badge/Plotly-5.18+-3F4F75?style=flat&logo=plotly&logoColor=white)
![Status](https://img.shields.io/badge/Status-Live-brightgreen?style=flat)

> **Live Demo →** [View on Streamlit Cloud](https://YOUR_APP_URL.streamlit.app)

An interactive 3-page sales analytics and forecasting dashboard built with Streamlit and Facebook Prophet. Analyse 4 years of retail sales data, explore trends by region and category, and forecast the next 12 months with confidence intervals.

---

## 📸 Screenshots

| Overview | Analysis | Forecast |
|---|---|---|
| KPI cards + revenue trend | Category & region breakdown | Prophet forecast + seasonality |

---

## ✨ Features

- **KPI Dashboard** — Revenue, profit, orders, margin, and units sold at a glance
- **Interactive Filters** — Filter by year, region, category, and segment across all pages
- **Revenue Trend** — Monthly revenue vs profit line chart with area fill
- **Category Analysis** — Pie chart, sub-category comparison, discount impact scatter
- **Top Products** — Ranked table of best-performing products
- **Prophet Forecasting** — 3–24 month ahead forecast with 95% confidence bands
- **Seasonality Decomposition** — Trend and yearly seasonal components visualised
- **Forecast Summary Table** — Monthly forecast values with upper/lower bounds

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| Streamlit | Web app framework |
| Facebook Prophet | Time-series forecasting |
| Plotly | Interactive charts |
| Pandas | Data manipulation |
| Scikit-learn | Supporting ML utilities |

---

## 🚀 Run Locally

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/sales-dashboard.git
cd sales-dashboard

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add dataset
# Download "Sample - Superstore.xls" from:
# https://www.kaggle.com/datasets/vivek468/superstore-dataset-final
# Place it in the project root folder

# 4. Run
streamlit run app.py
```

---

## ☁️ Deploy on Streamlit Cloud (Free)

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app** → select your repo → set main file to `app.py`
4. Click **Deploy** — live in ~2 minutes

---

## 📁 Project Structure

```
sales-dashboard/
├── app.py                  ← Main entry point
├── requirements.txt
├── .gitignore
├── pages/
│   ├── overview.py         ← KPI cards + revenue trend
│   ├── analysis.py         ← Category, region, product analysis
│   └── forecast.py         ← Prophet forecasting + seasonality
└── utils/
    ├── data_loader.py      ← Cached data loading + cleaning
    └── sidebar.py          ← Shared filter controls
```

---

## 📈 Dataset

**Sample Superstore** — a classic retail analytics dataset containing 4 years (2014–2017) of US retail orders across furniture, office supplies, and technology categories.

- 9,994 orders across 49 US states
- 4 regions: West, East, Central, South
- 3 customer segments: Consumer, Corporate, Home Office

---

## 👤 Author

**Jibran Shahid** — MS Data Science · University of Central Punjab

[![Portfolio](https://img.shields.io/badge/Portfolio-Visit-0A66C2?style=flat)](https://jb00911.github.io/jibranshahid.github.io)
[![Email](https://img.shields.io/badge/Email-Contact-D14836?style=flat&logo=gmail)](mailto:jibranshahid01000101@gmail.com)
