import streamlit as st
import pandas as pd
import os
from utils.data_loader import process_cadence_columns

# ... (your app setup) ...

st.set_page_config(
    page_title="Stanford RAPID Survey Question Codebook",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -----------------------------------------------------------------------------
# 1. LOCAL DATA LOADING
# -----------------------------------------------------------------------------
EC_FILEPATH = "data/early_care_data.csv"
CC_FILEPATH = "data/child_care_data.csv"

@st.cache_data
def load_local_csv(filepath):
    if not os.path.exists(filepath):
        return pd.DataFrame()
    try:
        df = pd.read_csv(filepath)
        df.columns = df.columns.str.strip()
        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].astype(str).str.strip()
        
        # Process total counts and drop raw week/baseline columns
        df = process_cadence_columns(df)
        return df
    except Exception:
        return pd.DataFrame()

def find_column(df, possibilities):
    if df.empty:
        return None
    for col in df.columns:
        for p in possibilities:
            if p.lower() in col.lower():
                return col
    return None

# Read local datasets
ec_df = load_local_csv(EC_FILEPATH)
cc_df = load_local_csv(CC_FILEPATH)

# Save to st.session_state for pages 1, 2, & 3
st.session_state["ec_df"] = ec_df
st.session_state["cc_df"] = cc_df

# Diagnostic feedback if files are missing
if ec_df.empty and cc_df.empty:
    st.error("⚠️ Local CSV files not detected! Please ensure `early_care_data.csv` and `child_care_data.csv` are placed in your `data/` folder.")

# -----------------------------------------------------------------------------
# 2. STYLING & HERO UI
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    [data-testid="stSidebar"] { display: none !important; }

    .block-container {
        padding-top: 3.5rem !important;
        padding-bottom: 2rem !important;
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        background-color: #FDFBF7 !important;
        color: #1E293B !important;
    }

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

    div[data-testid="stHorizontalBlock"] { margin-bottom: 8px !important; }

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
    div[data-testid="stHorizontalBlock"] .stButton > button:hover * {
        background-color: #D88C9A !important;
        color: #FFFFFF !important;
        border-color: #D88C9A !important;
    }

    .card {
        background-color: #FFFFFF;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #F0E6E8;
        box-shadow: 0 2px 8px rgba(216, 140, 154, 0.06);
        margin-top: 10px;
        margin-bottom: 14px;
    }

    .metric-value-pink {
        font-size: 2.1rem;
        font-weight: 700;
        color: #D88C9A !important;
    }

    .badge {
        background-color: #F7EBEA;
        color: #8C1515 !important;
        font-size: 0.8rem;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 16px;
        border: 1px solid #E8B4BC;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

# Hero Banner
st.markdown("""
<div class="hero-container">
    <div class="top-pill">Stanford RAPID Survey Project</div>
    <div class="hero-title">Question Codebook</div>
    <div class="hero-subtitle">Explore, filter, and search survey questions across Early Care (EC) and Child Care (CC) datasets.</div>
</div>
""", unsafe_allow_html=True)

# Navigation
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

# Metrics
m1, m2, m3 = st.columns(3)
with m1:
    val = f"{len(ec_df):,}" if not ec_df.empty else "0"
    st.markdown(f"""
    <div class="card">
        <div style="color: #64748B; font-size: 0.88rem; font-weight: 500;">Early Care (EC) Questions</div>
        <div class="metric-value-pink">{val}</div>
    </div>
    """, unsafe_allow_html=True)

with m2:
    val = f"{len(cc_df):,}" if not cc_df.empty else "0"
    st.markdown(f"""
    <div class="card">
        <div style="color: #64748B; font-size: 0.88rem; font-weight: 500;">Child Care (CC) Questions</div>
        <div class="metric-value-pink">{val}</div>
    </div>
    """, unsafe_allow_html=True)

with m3:
    total = len(ec_df) + len(cc_df)
    val = f"{total:,}" if total > 0 else "0"
    st.markdown(f"""
    <div class="card">
        <div style="color: #64748B; font-size: 0.88rem; font-weight: 500;">Total Database Coverage</div>
        <div class="metric-value-pink">{val}</div>
    </div>
    """, unsafe_allow_html=True)

# Content Preview
col_left, col_right = st.columns([1, 1])

with col_left:
    st.subheader("Recent Codebook Updates")
    st.markdown("""
    <div class="card">
        <span class="badge">Week 85 Follow-Up</span>
        <h4 style="margin-top: 10px; margin-bottom: 6px; color: #1E293B; font-size: 1.05rem;">ABACUS and Economic Hardship Items</h4>
        <p style="color: #475569; font-size: 0.92rem; margin: 0;">Updated response tracking for unemployment, child health needs, and family resilience measures.</p>
    </div>
    """, unsafe_allow_html=True)

with col_right:
    st.subheader("Featured Questions")
    sample_df = ec_df.head(2) if not ec_df.empty else pd.DataFrame()
    q_col = find_column(sample_df, ["question", "prompt"])
    v_col = find_column(sample_df, ["variable name", "variable", "id"])

    if not sample_df.empty and q_col and v_col:
        for _, row in sample_df.iterrows():
            st.markdown(f"""
            <div class="card">
                <span class="badge">{row[v_col]}</span>
                <p style="margin-top: 10px; font-weight: 500; color: #1E293B; font-size: 0.95rem; margin-bottom: 0;">"{row[q_col]}"</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card">
            <span class="badge">ABACUS_8</span>
            <p style="margin-top: 10px; font-weight: 500; color: #1E293B; font-size: 0.95rem; margin-bottom: 0;">"Select from the list any experiences that you have had since the COVID-19 pandemic began: I received unemployment money."</p>
        </div>
        """, unsafe_allow_html=True)