import streamlit as st, pandas as pd, numpy as np
from app.utils import load_table

st.title("2) Descriptive")

src = st.radio("Data source", ["Example (synthetic)","Upload"], horizontal=True)
if src=="Example (synthetic)":
    df = load_table("data/data_processed/epi_synth.csv")
else:
    up = st.file_uploader("CSV/Excel", type=["csv","xlsx"])
    if not up: st.stop()
    df = load_table(up)

st.subheader("Preview")
st.dataframe(df.head(30))

# prevalence
if "disease" in df.columns:
    st.subheader("Prevalence (disease)")
    prev_overall = df["disease"].mean()
    st.write(f"Overall: **{prev_overall:.3f}**")
    if "exposure" in df.columns:
        st.write("By exposure:")
        st.table(df.groupby("exposure")["disease"].mean().rename("Prevalence"))

# incidence rate
if set(["event_count","person_time"]).issubset(df.columns):
    st.subheader("Incidence rate (events / person-time)")
    ir = df["event_count"].sum()/df["person_time"].sum()
    st.write(f"Overall IR: **{ir:.4f}**")
    if "exposure" in df.columns:
        st.write("By exposure:")
        by = (df.groupby("exposure")["event_count"].sum()/
              df.groupby("exposure")["person_time"].sum())
        st.table(by.rename("IR"))
