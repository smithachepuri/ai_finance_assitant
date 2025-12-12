import streamlit as st
from core.config_loader import load_config

st.set_page_config(page_title="AI Finance Assistant", layout="wide")
st.title("Finnie AI Finance Assistant")

config = load_config()
st.write("Config loaded:", config)
