# components/hero.py
import streamlit as st

def render_hero():
    st.markdown("""
        <div class="hero-container">
            <div class="stanford-pill">Stanford RAPID Survey Project</div>
            <div class="hero-title">Question Explorer</div>
            <div class="hero-subtitle">
                Access, search, and analyze survey question families across Early Childhood and Childcare datasets with AI semantic insight.
            </div>
        </div>
    """, unsafe_allow_html=True)