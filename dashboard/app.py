"""Toronto Student Cost of Living — interactive dashboard.

Run:  streamlit run dashboard/app.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]

st.set_page_config(page_title="Toronto Student Cost of Living", page_icon="🇨🇦", layout="wide")
st.title("🇨🇦 Toronto Student Cost of Living")
st.markdown(
    "How much do university students in Toronto spend in an average month "
    "on **rent and groceries**? All figures in Canadian dollars (CAD), "
    "from published sources — see `SOURCES.md`."
)

# --- Headline metrics -------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Shared room", "$840 – $1,100 / mo", "StatCan Q2 2026 + guides")
c2.metric("1-bed, sitting tenant", "$1,761 / mo", "CMHC, Oct 2025")
c3.metric("1-bed, new lease", "$2,090 – $2,222 / mo", "StatCan / Rentals.ca")
c4.metric("Groceries (cook at home)", "$310 – $400 / mo", "StatCan-based")

st.divider()

# --- Scenario explorer ------------------------------------------------------
scenarios = pd.read_csv(ROOT / "outputs" / "scenario_budgets.csv")
choice = st.selectbox("Pick a way to live in Toronto:", scenarios["scenario"].tolist())
row = scenarios.loc[scenarios["scenario"] == choice].iloc[0]
a, b, c = st.columns(3)
a.metric("Rent / residence", f"${int(row.rent_cad):,}")
b.metric("Food", f"${int(row.food_cad):,}" if row.food_cad else "included")
c.metric("Total per month", f"${int(row.total_cad):,}")

st.subheader("Monthly budget by scenario — rent + food")
st.image(str(ROOT / "visuals" / "monthly_budget_scenarios.png"))

# --- Rent -------------------------------------------------------------------
st.subheader("Rent: sitting tenants vs asking rents")
st.markdown(
    "A student signing a **new lease** pays the asking rent — $330–$460/month "
    "more than the CMHC sitting average on a one-bedroom."
)
st.image(str(ROOT / "visuals" / "rent_by_housing_type.png"))

# --- Residence --------------------------------------------------------------
st.subheader("On-campus residence by university (room + food)")
st.image(str(ROOT / "visuals" / "residence_by_university.png"))

# --- Groceries --------------------------------------------------------------
st.subheader("Groceries")
st.markdown(
    "A 15-staple basket cost **$91.87 in January 2026**, up 5.3% from a year "
    "earlier — driven by beef sirloin (+43%) and coffee (+38%)."
)
g1, g2 = st.columns(2)
g1.image(str(ROOT / "visuals" / "grocery_basket_jan2026.png"),
         caption="15 staples, January 2026 prices (StatCan table 18-10-0002-01)")
g2.image(str(ROOT / "visuals" / "grocery_price_changes.png"),
         caption="Biggest price movers, Jan 2025 → Jan 2026")

st.divider()
st.caption(
    "Sources: CMHC Rental Market Survey (Oct 2025); Rentals.ca / Urbanation "
    "National Rent Report (Oct–Nov 2025); Statistics Canada tables 46-10-0092-01 "
    "and 18-10-0002-01; University of Toronto, TMU and York University published "
    "fees. Full citations in SOURCES.md. Built by Abel Sebhatleab."
)
