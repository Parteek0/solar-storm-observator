import streamlit as st
import pandas as pd
import plotly.express as px
from fetch_data import build_table

st.set_page_config(page_title="Solar Storm Observatory", layout="wide")
st.title("☀️ Solar Storm Observatory")
st.caption(
    "Educational explorer using NASA CCMC DONKI data. "
    "Not an operational space-weather warning system."
)

# ---------- Sidebar ----------
st.sidebar.header("Filters")
start = st.sidebar.date_input("Start date", pd.to_datetime("2024-01-01"))
end = st.sidebar.date_input("End date", pd.to_datetime("2024-03-31"))

if start > end:
    st.error("Start date, end date se pehle honi chahiye.")
    st.stop()


@st.cache_data(show_spinner="NASA DONKI se data aa raha hai...")
def load(start, end):
    return build_table(str(start), str(end))


try:
    df = load(start, end)
except Exception as e:
    st.error(f"Data laane me error aaya: {e}")
    st.stop()

if df.empty:
    st.warning("Is date range me koi event nahi mila.")
    st.stop()

all_types = df["type"].unique().tolist()
types = st.sidebar.multiselect("Event type", all_types, default=all_types)
filtered = df[df["type"].isin(types)]

# ---------- Metrics ----------
c1, c2, c3 = st.columns(3)
c1.metric("Flares", int((filtered["type"] == "Flare").sum()))
c2.metric("CMEs", int((filtered["type"] == "CME").sum()))
c3.metric(
    "Geomagnetic Storms",
    int((filtered["type"] == "Geomagnetic Storm").sum()),
)

# ---------- Timeline ----------
fig = px.scatter(
    filtered,
    x="time",
    y="type",
    color="type",
    hover_data=["id", "detail", "linked"],
    title="Event timeline",
)
st.plotly_chart(fig, use_container_width=True)

# ---------- Weekly counts ----------
weekly = (
    filtered.set_index("time")
    .groupby("type")
    .resample("W")
    .size()
    .reset_index(name="count")
)
fig2 = px.bar(
    weekly, x="time", y="count", color="type", title="Events per week"
)
st.plotly_chart(fig2, use_container_width=True)

# ---------- Flare classes ----------
flares = filtered[filtered["type"] == "Flare"].copy()
if not flares.empty:
    flares["class"] = flares["detail"].str[0]
    fig3 = px.histogram(
        flares.sort_values("class"),
        x="class",
        title="Flare classes (A, B, C, M, X)",
    )
    st.plotly_chart(fig3, use_container_width=True)

# ---------- Details table ----------
st.subheader("Event details")
st.dataframe(
    filtered,
    use_container_width=True,
    column_config={"link": st.column_config.LinkColumn("DONKI link")},
)

st.info(
    "Note: DONKI links are analyst annotations. "
    "Date proximity alone does not prove causation."
)
st.caption("Data: NASA CCMC DONKI.")