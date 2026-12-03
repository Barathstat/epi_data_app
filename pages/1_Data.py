import streamlit as st, pandas as pd
from app.utils import load_table

st.title("1) Data — Load / Preview")

src = st.radio("Choose source", ["Example (synthetic)","Upload file"], horizontal=True)

df = None
if src=="Example (synthetic)":
    path = st.text_input("Path", "data/data_processed/epi_synth.csv")
    if st.button("Load example"):
        try:
            df = load_table(path)
        except Exception as e:
            st.error(str(e))
else:
    up = st.file_uploader("Upload CSV/Excel", type=["csv","xlsx"])
    if up: df = load_table(up)

if df is not None:
    st.success(f"Rows: {len(df):,}  |  Columns: {len(df.columns)}")
    st.dataframe(df.head(50))
    st.caption("Tip: clean data in a separate script/notebook → write the cleaned table to data/data_processed/")
