import sys
from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from preprocess import engineer_features, load_raw_data
from recommend import recommend_stations, train_risk_model

st.set_page_config(
    page_title="EVChargeIQ | Smart EV Charging & Grid Analytics",
    page_icon="⚡",
    layout="wide",
)

st.title("⚡ EVChargeIQ — Smart EV Charging Demand & Station Recommendation")
st.caption("PostgreSQL • Python Feature Engineering • Peak Risk ML • Interactive Analytics")


@st.cache_data
def get_data() -> pd.DataFrame:
    return engineer_features(load_raw_data())


@st.cache_resource
def get_model(df: pd.DataFrame):
    return train_risk_model(df)


try:
    df = get_data()
except Exception as exc:
    st.error(f"Could not load dataset: {exc}")
    st.stop()

model, test_acc, _ = get_model(df)

# Sidebar filters
st.sidebar.header("Recommendation Controls")
zones = sorted(df["city_zone"].dropna().unique().tolist())
selected_zone = st.sidebar.selectbox("Select City Zone", zones, index=0)
selected_hour = st.sidebar.slider("Target Hour of Day (0–23)", min_value=0, max_value=23, value=18)
top_n = st.sidebar.slider("Top Station Types to Show", min_value=1, max_value=3, value=3)

# Top KPI row
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Records", f"{len(df):,}")
col2.metric("Avg Grid Load", f"{df['grid_load_mw'].mean():.1f} MW")
col3.metric("Avg Renewable Share", f"{df['renewable_energy_used_percent'].mean():.1f}%")
col4.metric("Risk Model Accuracy", f"{test_acc:.1%}")

st.divider()

# Station recommendations
st.subheader(f"Top Station Recommendations — {selected_zone} Zone @ {selected_hour:02d}:00")
recs = recommend_stations(df, city_zone=selected_zone, target_hour=selected_hour, top_n=top_n)
st.dataframe(recs, use_container_width=True, hide_index=True)

# Hourly trends
st.subheader("Hourly Energy Dispensed & Grid Load Trends")
hourly_summary = (
    df.groupby("hour", as_index=False)
    .agg(
        avg_energy_kwh=("energy_dispensed_kwh", "mean"),
        avg_grid_load_mw=("grid_load_mw", "mean"),
    )
    .set_index("hour")
    .round(2)
)

chart_col1, chart_col2 = st.columns(2)
with chart_col1:
    st.markdown("**Average Energy Dispensed (kWh) by Hour**")
    st.line_chart(hourly_summary["avg_energy_kwh"])

with chart_col2:
    st.markdown("**Average Grid Load (MW) by Hour**")
    st.line_chart(hourly_summary["avg_grid_load_mw"])

# Filtered raw preview
with st.expander("Inspect Filtered Zone Records"):
    zone_df = df[df["city_zone"] == selected_zone][
        [
            "date_time",
            "city_zone",
            "station_type",
            "vehicles_charged",
            "energy_dispensed_kwh",
            "grid_load_mw",
            "renewable_energy_used_percent",
            "peak_load_risk",
        ]
    ].tail(25)
    st.dataframe(zone_df, use_container_width=True, hide_index=True)