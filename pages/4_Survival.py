import io
from contextlib import redirect_stdout
import streamlit as st, pandas as pd, matplotlib.pyplot as plt
from lifelines import KaplanMeierFitter, CoxPHFitter
from app.utils import load_table

st.title("4) Survival — KM & Cox PH")

src = st.radio("Data", ["Example (synthetic)","Upload"], horizontal=True)
if src=="Example (synthetic)":
    df = load_table("data/data_processed/epi_synth.csv")
else:
    up = st.file_uploader("CSV/Excel", type=["csv","xlsx"])
    if not up: st.stop()
    df = load_table(up)

time_col = st.selectbox("Time", [c for c in df.columns if "time" in c.lower()])
event_col = st.selectbox("Event (1=event,0=censor)", [c for c in df.columns if set(df[c].dropna().unique())<=set([0,1])])
group = st.selectbox("KM stratify by (optional)", ["(none)"]+list(df.columns))

if st.button("Plot KM"):
    kmf = KaplanMeierFitter()
    fig = plt.figure()
    if group!="(none)":
        for g,sub in df.groupby(group):
            kmf.fit(sub[time_col], event_observed=sub[event_col], label=str(g))
            kmf.plot_survival_function()
    else:
        kmf.fit(df[time_col], event_observed=df[event_col], label="All")
        kmf.plot_survival_function()
    st.pyplot(fig)

covars = st.multiselect("Cox covariates", [c for c in df.columns if c not in [time_col,event_col]])
if st.button("Fit Cox") and covars:
    use = df[[time_col,event_col]+covars].dropna()
    cph = CoxPHFitter()
    cph.fit(use, duration_col=time_col, event_col=event_col)
    st.subheader("Hazard ratios (95% CI)")
    summ = cph.summary[["exp(coef)", "exp(coef) lower 95%", "exp(coef) upper 95%", "p"]]
    summ.columns = ["HR","HR 2.5%","HR 97.5%","p"]
    st.dataframe(summ)
    buf = io.StringIO()
    with redirect_stdout(buf):
        cph.print_summary()
    st.text(buf.getvalue())
