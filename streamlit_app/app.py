from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

BASE = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="Bluestock MF Dashboard", layout="wide")
st.title("Bluestock mutual fund analytics")
funds = pd.read_csv(BASE / "data/processed/funds.csv")
nav = pd.read_csv(BASE / "data/processed/nav_daily.csv", parse_dates=["date"])
metrics = pd.read_csv(BASE / "data/processed/performance_metrics.csv")
selected_category = st.sidebar.multiselect("Category", sorted(funds["category"].unique()), default=sorted(funds["category"].unique()))
selected_risk = st.sidebar.multiselect("Risk label", sorted(funds["risk_label"].unique()), default=sorted(funds["risk_label"].unique()))
filtered_funds = funds[funds["category"].isin(selected_category) & funds["risk_label"].isin(selected_risk)]
filtered_nav = nav[nav["scheme_code"].isin(filtered_funds["scheme_code"])]
page = st.sidebar.radio("Page", ["Overview", "Performance", "Risk", "Advanced"])
if page == "Overview":
    st.plotly_chart(px.line(filtered_nav.merge(funds, on="scheme_code"), x="date", y="nav", color="fund_name"), use_container_width=True)
elif page == "Performance":
    st.plotly_chart(px.bar(filtered_funds.merge(metrics, on="scheme_code"), x="fund_name", y="sharpe_ratio", color="asset_class"), use_container_width=True)
elif page == "Risk":
    st.plotly_chart(px.scatter(filtered_funds.merge(metrics, on="scheme_code"), x="annual_volatility", y="cagr", size="scheme_aum_cr", color="risk_label"), use_container_width=True)
else:
    frontier = pd.read_csv(BASE / "data/processed/efficient_frontier.csv")
    st.plotly_chart(px.scatter(frontier, x="expected_volatility", y="expected_return", color="sharpe_ratio"), use_container_width=True)
