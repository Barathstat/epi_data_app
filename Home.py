import streamlit as st
st.set_page_config(page_title="Epi Data App", layout="wide")
st.title("📊 Epidemiology Data App")
st.markdown("""
Use the sidebar to open pages:
- **1) Data**: load/upload & preview
- **2) Descriptive**: prevalence, incidence, tables
- **3) Regression**: Logistic (OR) / Poisson (IRR with offset)
- **4) Survival**: Kaplan–Meier & Cox PH (HR)
""")
st.info("Tip: keep raw files in `data/data_raw/` and create clean analysis tables in `data/data_processed/`.")
