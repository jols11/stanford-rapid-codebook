import streamlit as st
import pandas as pd
from utils.data_loader import load_all_datasets, get_active_dataframe

st.set_page_config(
    page_title="Advanced Search - Stanford RAPID Codebook",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    [data-testid="stSidebar"] {
        display: none !important;
    }

    .block-container {
        padding-top: 3.5rem !important;
        padding-bottom: 2rem !important;
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        background-color: #FDFBF7 !important;
        color: #1E293B !important;
    }

    /* -------------------------------------------------------------------------
       TABLE & UNIFORM COMPACT HEADER STYLING
    ------------------------------------------------------------------------- */
    table {
        width: 100% !important;
        border-collapse: collapse !important;
        background-color: #FFFFFF !important;
        border-radius: 12px !important;
        overflow: hidden !important;
        border: 1px solid #EFEAE1 !important;
    }

    /* Header Styling: Compact font size, normal word breaks, aligned with all headers */
    th {
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        color: #1E293B !important;
        background-color: #FAF7F2 !important;
        padding: 10px 12px !important;
        text-align: left !important;
        vertical-align: bottom !important;
        border-bottom: 2px solid #EFEAE1 !important;
        white-space: normal !important;
        word-break: normal !important;
        hyphens: none !important;
        min-width: 90px !important;
    }

    /* Cell Body Styling: Full multiline text wrapping */
    td {
        white-space: normal !important;
        word-break: break-word !important;
        overflow-wrap: break-word !important;
        vertical-align: top !important;
        padding: 12px 14px !important;
        font-size: 0.88rem !important;
        color: #334155 !important;
        border-bottom: 1px solid #F1F5F9 !important;
    }

    /* Search Inputs & Widgets */
    label[data-testid="stWidgetLabel"], label, label * {
        color: #1E293B !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
    }

    div[data-testid="stTextInput"] input {
        background-color: #FAF7F2 !important;
        color: #1E293B !important;
        border: 1px solid #D88C9A !important;
        border-radius: 8px !important;
    }

    div[data-testid="stTextInput"] input::placeholder {
        color: #64748B !important;
    }

    /* Hero Banner Styling */
    .hero-container {
        background-color: #FAF7F2;
        padding: 28px 32px 22px 32px;
        border-radius: 16px;
        border: 1px solid #EFEAE1;
        margin-bottom: 10px !important;
    }

    .top-pill {
        background-color: #8C1515;
        color: #FFFFFF !important;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 5px 14px;
        border-radius: 20px;
        display: inline-block;
        margin-bottom: 10px;
    }

    .hero-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B !important;
        margin-bottom: 6px;
    }

    .hero-subtitle {
        font-size: 1rem;
        color: #64748B !important;
        margin-bottom: 0;
    }

    /* Navigation Buttons & Soft Pink Hover */
    div[data-testid="stHorizontalBlock"] {
        margin-bottom: 8px !important;
    }

    div[data-testid="stHorizontalBlock"] .stButton > button {
        background-color: #FFFFFF !important;
        color: #1E293B !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 12px !important;
        padding: 10px 18px !important;
        font-weight: 600 !important;
        font-size: 0.92rem !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02) !important;
        transition: all 0.2s ease-in-out !important;
        white-space: nowrap !important;
    }

    div[data-testid="stHorizontalBlock"] .stButton > button:hover,
    div[data-testid="stHorizontalBlock"] .stButton > button:hover *,
    div[data-testid="stHorizontalBlock"] .stButton > button:hover p,
    div[data-testid="stHorizontalBlock"] .stButton > button:hover span {
        background-color: #D88C9A !important;
        color: #FFFFFF !important;
        border-color: #D88C9A !important;
    }
</style>
""", unsafe_allow_html=True)

# Hero Header
st.markdown("""
<div class="hero-container">
    <div class="top-pill">Stanford RAPID Survey Project</div>
    <div class="hero-title">Advanced Search & Filters</div>
    <div class="hero-subtitle">Search across Variable Names, Questions, and Answer Options with full text visibility.</div>
</div>
""", unsafe_allow_html=True)

# Top Navigation Bar
n1, n2, n3, n4, _ = st.columns([1.2, 2.1, 2.1, 1.6, 3])
with n1:
    if st.button("Home", key="nav_home"):
        st.switch_page("app.py")
with n2:
    if st.button("Browse By Question Domain", key="nav_browse"):
        st.switch_page("pages/1_Browse_By_Domain.py")
with n3:
    if st.button("Advanced Search & Filters", key="nav_search"):
        st.switch_page("pages/2_Search.py")
with n4:
    if st.button("AI Explorer", key="nav_ai"):
        st.switch_page("pages/3_AI_Explorer.py")

# Load Active Dataset
load_all_datasets()
df = get_active_dataframe()

# Dataset Toggle
st.markdown("### Dataset Grouping")
if "browse_dataset_group" not in st.session_state:
    st.session_state.browse_dataset_group = "Early Care (EC)"

g1, g2, _ = st.columns([1.5, 1.5, 7])
with g1:
    if st.button("Early Care (EC)", key="search_ec_btn"):
        st.session_state.browse_dataset_group = "Early Care (EC)"
        st.rerun()
with g2:
    if st.button("Child Care (CC)", key="search_cc_btn"):
        st.session_state.browse_dataset_group = "Child Care (CC)"
        st.rerun()

st.info(f"Currently Searching: **{st.session_state.browse_dataset_group}** ({len(df)} total questions loaded)")

# Keyword Input Field
search_query = st.text_input("Enter keywords (e.g., stress, child care, income):", "")

if df.empty:
    st.error("⚠️ No survey data loaded. Please check your data directory or CSV files.")
else:
    if search_query.strip():
        query = search_query.lower().strip()
        mask = df.apply(
            lambda row: row.astype(str).str.lower().str.contains(query, regex=False).any(), 
            axis=1
        )
        results_df = df[mask]
        
        st.subheader(f"Results for '{search_query}' ({len(results_df)} matching questions)")
        st.table(results_df.drop_duplicates().reset_index(drop=True))
    else:
        st.subheader("All Questions")
        st.table(df.drop_duplicates().reset_index(drop=True))