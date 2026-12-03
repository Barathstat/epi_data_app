import streamlit as st, pandas as pd
from app.utils import load_table, fit_logit, fit_poisson

st.title("3) Regression — Logistic (OR) / Poisson (IRR)")

src = st.radio("Data", ["Example (synthetic)","Upload"], horizontal=True)
if src=="Example (synthetic)":
    df = load_table("data/data_processed/epi_synth.csv")
else:
    up = st.file_uploader("CSV/Excel", type=["csv","xlsx"])
    if not up: st.stop()
    df = load_table(up)

st.write("Columns:", list(df.columns))

model_type = st.selectbox("Model", ["Logistic (binary outcome)","Poisson (counts with offset)"])
robust = st.checkbox("Robust SE (HC1)")
cluster = st.text_input("Cluster column (optional)", value="")

if model_type.startswith("Logistic"):
    outcome = st.selectbox("Outcome (0/1)", [c for c in df.columns if df[c].dropna().isin([0,1]).all()])
    predict = st.multiselect("Predictors", [c for c in df.columns if c!=outcome])
    if st.button("Run logistic") and predict:
        cov_type, cov_kw = (None, None)
        if cluster and cluster in df.columns:
            cov_type, cov_kw = "cluster", {"groups": df[cluster]}
        elif robust:
            cov_type = "HC1"
        res, or_table = fit_logit(df, outcome, predict, cov_type, cov_kw)
        st.subheader("Odds Ratios (95% CI)")
        st.dataframe(or_table)
        st.text(res.summary())
else:
    outcome = st.selectbox("Count column", [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])])
    offset_options = list(dict.fromkeys([c for c in df.columns if "time" in c.lower() or "pt" in c.lower()] + list(df.columns)))
    offset = st.selectbox("Offset (person-time)", offset_options)
    predict = st.multiselect("Predictors", [c for c in df.columns if c not in [outcome, offset]])
    if st.button("Run Poisson") and predict:
        cov_type, cov_kw = (None, None)
        if cluster and cluster in df.columns:
            cov_type, cov_kw = "cluster", {"groups": df[cluster]}
        elif robust:
            cov_type = "HC1"
        res, irr_table = fit_poisson(df, outcome, predict, offset, cov_type, cov_kw)
        st.subheader("Incidence Rate Ratios (95% CI)")
        st.dataframe(irr_table)
        st.text(res.summary())
