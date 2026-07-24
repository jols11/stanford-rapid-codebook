# components/theme.py
import streamlit as st

def load_theme(*args, **kwargs):
    try:
        with open("assets/styles.css", "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass