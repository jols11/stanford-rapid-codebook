import streamlit as st
import pandas as pd
import os
from utils.data_loader import load_all_datasets, get_active_dataframe

st.set_page_config(
    page_title="Browse By Question Domain - Stanford RAPID Codebook",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Ensure datasets are loaded into session_state
load_all_datasets()

# -----------------------------------------------------------------------------
# 1. HELPER: LOAD ACTIVE DOMAIN MAPPING LOOKUP TABLE
# -----------------------------------------------------------------------------
@st.cache_data
def load_domain_mapping(filepath: str) -> pd.DataFrame:
    """Loads a specific domain mapping CSV (EC or CC)."""
    if os.path.exists(filepath):
        df = pd.read_csv(filepath)
        df.columns = df.columns.str.strip()
        return df
    return pd.DataFrame(columns=["Domain", "Variable Abbreviation"])

# -----------------------------------------------------------------------------
# 2. CUSTOM STYLING (Soft Pink Hover & Off-White Palette)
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

    /* Hero Header Banner */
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

    /* -------------------------------------------------------------------------
       1. GLOBAL BUTTON HOVER EFFECT (Solid Dusty Rose Background + White Text)
       ------------------------------------------------------------------------- */
    /* Target all standard secondary buttons (Nav bar, Dataset Grouping, Unselected Domains) */
    div.stButton > button {
        background-color: #FFFFFF !important;
        color: #1E293B !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease-in-out !important;
    }

    /* Active hover state across all standard buttons */
    div.stButton > button:hover {
        background-color: #D58A94 !important; /* Solid dusty rose fill */
        color: #FFFFFF !important;             /* White text */
        border-color: #D58A94 !important;
    }

    div.stButton > button:hover * {
        color: #FFFFFF !important;             /* Ensures icon/label text turns white */
    }

    /* -------------------------------------------------------------------------
       2. TOP HORIZONTAL NAV BAR SPECIFICS
       ------------------------------------------------------------------------- */
    div[data-testid="stHorizontalBlock"] { margin-bottom: 8px !important; }

    div[data-testid="stHorizontalBlock"] .stButton > button {
        padding: 10px 18px !important;
        font-size: 0.92rem !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02) !important;
        white-space: nowrap !important;
    }

    /* -------------------------------------------------------------------------
       3. DOMAIN PILL SPECIFICS (Unselected vs Selected)
       ------------------------------------------------------------------------- */
    /* Unselected Domain Buttons */
    div[class*="element-container"]:has(.domain-pill-unselected) + div[class*="element-container"] button {
        border-radius: 18px !important;
        font-size: 0.85rem !important;
        padding: 5px 12px !important;
        min-height: 34px !important;
    }

    /* Selected Domain Buttons (Active State: Stanford Cardinal Red) */
    div[class*="element-container"]:has(.domain-pill-selected) + div[class*="element-container"] button,
    button[kind="primary"] {
        background-color: #8C1515 !important;
        color: #FFFFFF !important;
        border: 1px solid #8C1515 !important;
        border-radius: 18px !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        padding: 5px 12px !important;
        min-height: 34px !important;
        box-shadow: 0 2px 5px rgba(140, 21, 21, 0.25) !important;
    }

    div[class*="element-container"]:has(.domain-pill-selected) + div[class*="element-container"] button *,
    button[kind="primary"] * {
        color: #FFFFFF !important;
    }
</style>
""", unsafe_allow_html=True)

# Hero Banner
st.markdown("""
<div class="hero-container">
    <div class="top-pill">Stanford RAPID Survey Project</div>
    <div class="hero-title">Browse By Question Domain</div>
    <div class="hero-subtitle">Select domain tags to filter survey questions by variable abbreviation.</div>
</div>
""", unsafe_allow_html=True)

# Navigation Bar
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

# -----------------------------------------------------------------------------
# 3. DATASET GROUP TOGGLE & DYNAMIC MAPPING SELECTION
# -----------------------------------------------------------------------------
st.markdown("### Dataset Grouping")
if "browse_dataset_group" not in st.session_state:
    st.session_state.browse_dataset_group = "Early Care (EC)"

g1, g2, _ = st.columns([1.2, 1.2, 7.6])
with g1:
    if st.button("Early Care (EC)", key="btn_ec_browse"):
        if st.session_state.browse_dataset_group != "Early Care (EC)":
            st.session_state.browse_dataset_group = "Early Care (EC)"
            st.session_state.selected_domains = set()
            st.rerun()
with g2:
    if st.button("Child Care (CC)", key="btn_cc_browse"):
        if st.session_state.browse_dataset_group != "Child Care (CC)":
            st.session_state.browse_dataset_group = "Child Care (CC)"
            st.session_state.selected_domains = set()
            st.rerun()

active_group = st.session_state.browse_dataset_group
active_df = get_active_dataframe()

if active_group == "Early Care (EC)":
    mapping_filepath = "data/ec_domain_mapping.csv"
else:
    mapping_filepath = "data/cc_domain_mapping.csv"

mapping_df = load_domain_mapping(mapping_filepath)

if "selected_domains" not in st.session_state:
    st.session_state.selected_domains = set()

st.subheader(f"Select Domains ({active_group})")

# Render Domain Buttons using Active Mapping Table
if not mapping_df.empty and "Domain" in mapping_df.columns:
    grid_cols = st.columns(4)
    domain_list = sorted(mapping_df["Domain"].dropna().unique().tolist())

    for idx, domain in enumerate(domain_list):
        col = grid_cols[idx % 4]
        is_selected = domain in st.session_state.selected_domains
        btn_label = f"✓  {domain}" if is_selected else f"+  {domain}"
        btn_type = "primary" if is_selected else "secondary"
        marker_class = "domain-pill-selected" if is_selected else "domain-pill-unselected"

        with col:
            st.markdown(f'<div class="{marker_class}"></div>', unsafe_allow_html=True)
            if st.button(btn_label, key=f"domain_btn_{idx}", type=btn_type, use_container_width=True):
                if is_selected:
                    st.session_state.selected_domains.remove(domain)
                else:
                    st.session_state.selected_domains.add(domain)
                st.rerun()
else:
    st.warning(f"⚠️ Could not load mapping file at `{mapping_filepath}`. Ensure headers are 'Domain' and 'Variable Abbreviation'.")

# -----------------------------------------------------------------------------
# 4. FILTER QUESTIONS WITH PREFIX-STRIPPING (HANDLES CC. / EC. PREFIXES)
# -----------------------------------------------------------------------------
# -----------------------------------------------------------------------------
# 4. FILTER QUESTIONS WITH ROBUST PREFIX-STRIPPING & DEBUGGING
# -----------------------------------------------------------------------------
def find_variable_column(df):
    for col in df.columns:
        if any(term in col.lower() for term in ["varname", "variable name", "var_name", "variable", "id"]):
            return col
    return df.columns[0] if not df.empty else None

var_col = find_variable_column(active_df)
filtered_df = active_df.copy()

if st.session_state.selected_domains and not filtered_df.empty and not mapping_df.empty and var_col:
    # 1. Extract selected domain abbreviations
    selected_rows = mapping_df[mapping_df["Domain"].isin(st.session_state.selected_domains)]
    selected_abbrevs = [
        str(abbrev).strip().upper() 
        for abbrev in selected_rows["Variable Abbreviation"].dropna().tolist() 
        if str(abbrev).strip()
    ]
    
    # 2. Matching function with thorough prefix cleaning
    def matches_abbrev(val):
        if pd.isna(val):
            return False
        
        val_str = str(val).strip().upper()
        
        # Remove common prefixes like "EC.", "CC.", "EC_", "CC_" if present
        for prefix in ["EC.", "CC.", "EC_", "CC_"]:
            if val_str.startswith(prefix):
                val_str = val_str[len(prefix):]
                break

        # Check against each active domain abbreviation
        for abbrev in selected_abbrevs:
            # Matches exact start (e.g. ABACUS_1 starting with ABACUS)
            # or boundary match (e.g. DEMO_ABACUS_1)
            if (
                val_str.startswith(abbrev) or 
                val_str.startswith(f"{abbrev}_") or 
                val_str.startswith(f"{abbrev}-") or 
                f"_{abbrev}" in val_str
            ):
                return True
        return False

    filtered_df = filtered_df[filtered_df[var_col].apply(matches_abbrev)]

    # -------------------------------------------------------------------------
    # DEBUG EXPANDER (Helps diagnose CSV header or data format mismatches)
    # -------------------------------------------------------------------------
    with st.expander("🛠️ Debug Information (Click to inspect domain matching)", expanded=False):
        st.write("**Active Dataset Group:**", active_group)
        st.write("**Detected Variable Column Name:**", var_col)
        st.write("**Selected Domains:**", list(st.session_state.selected_domains))
        st.write("**Extracted Abbreviations from CSV:**", selected_abbrevs)
        if not active_df.empty:
            st.write("**Sample Variable Names in Dataset:**", active_df[var_col].dropna().head(10).tolist())

st.markdown("<br>", unsafe_allow_html=True)
st.subheader(f"Matching Results ({len(filtered_df)} Questions Found in {active_group})")

if filtered_df.empty and st.session_state.selected_domains:
    st.info(f"No questions matched the selected domain abbreviation(s) in **{active_group}**.")
else:
    st.dataframe(filtered_df.drop_duplicates(), use_container_width=True)