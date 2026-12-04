import pandas as pd, streamlit as st
@st.cache_data
def load(): return pd.read_csv("data/sample_designs.csv",dtype=str).fillna("")
def active(): d=load();return d[d.active.str.lower()=="true"]
def by_code(c):
    d=active();r=d[d.code==c.strip().upper()];return r.iloc[0].to_dict() if len(r) else None
