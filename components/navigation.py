# components/navigation.py
import streamlit as st

def render_horizontal_nav():
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.page_link("app.py", label="Home", use_container_width=True)
    with col2:
        st.page_link("pages/1_Browse_By_Domain.py", label="Browse By Question Domain", use_container_width=True)
    with col3:
        st.page_link("pages/2_Search.py", label="Advanced Search", use_container_width=True)
    with col4:
        st.page_link("pages/3_AI_Explorer.py", label="AI Semantic Search", use_container_width=True)