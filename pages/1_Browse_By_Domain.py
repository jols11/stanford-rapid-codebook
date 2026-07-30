import streamlit as st
import pandas as pd
import os
from utils.data_loader import load_all_datasets, get_active_dataframe

st.set_page_config(
    page_title="Browse By Question Domain - Stanford RAPID Codebook",
    layout="wide",
    initial_sidebar_state="collapsed"
)
import streamlit as st
from utils.data_loader import display_cache_notice, load_all_datasets, get_active_dataframe

st.set_page_config(page_title="Browse By Domain", layout="wide")

# Ensure datasets are loaded into session state
load_all_datasets()

# Render the notice box right at the top of the page
display_cache_notice()

# ... rest of your existing domain filtering/selection UI code below ...

# Load active datasets into session_state
load_all_datasets()

@st.cache_data
def load_domain_mapping(filepath: str) -> pd.DataFrame:
    """Loads a specific domain mapping CSV (EC or CC)."""
    if os.path.exists(filepath):
        df = pd.read_csv(filepath)
        df.columns = df.columns.str.strip()
        return df
    return pd.DataFrame(columns=["Domain", "Variable Abbreviation"])

# -----------------------------------------------------------------------------
# CUSTOM STYLING & COMPACT TABLE HEADER FIX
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

/* Cell Body Styling: Full multiline text wrapping for questions */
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

/* Navigation Bar & Soft Pink Button Hover */
div.stButton > button {
    background-color: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease-in-out !important;
}

div.stButton > button:hover {
    background-color: #D58A94 !important;
    color: #FFFFFF !important;
    border-color: #D58A94 !important;
}

div.stButton > button:hover * { color: #FFFFFF !important; }

div[data-testid="stHorizontalBlock"] { margin-bottom: 8px !important; }

div[data-testid="stHorizontalBlock"] .stButton > button {
    padding: 10px 18px !important;
    font-size: 0.92rem !important;
    box-shadow: 0 2px 4px rgba(0,0,0,0.02) !important;
    white-space: nowrap !important;
}

/* Domain Pill Toggle Specifics */
div[class*="element-container"]:has(.domain-pill-unselected) + div[class*="element-container"] button {
    border-radius: 18px !important;
    font-size: 0.85rem !important;
    padding: 5px 12px !important;
    min-height: 34px !important;
}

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

# Dataset Group Toggle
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

mapping_filepath = "data/ec_domain_mapping.csv" if active_group == "Early Care (EC)" else "data/cc_domain_mapping.csv"
mapping_df = load_domain_mapping(mapping_filepath)

if "selected_domains" not in st.session_state:
    st.session_state.selected_domains = set()

st.subheader(f"Select Domains ({active_group})")

# Render Domain Pills Grid
if not mapping_df.empty and "Domain" in mapping_df.columns:
    grid_cols = st.columns(4)
    domain_list = sorted(mapping_df["Domain"].dropna().unique().tolist())

    for idx, domain in enumerate(domain_list):
        col = grid_cols[idx % 4]
        is_selected = domain in st.session_state.selected_domains
        btn_label = f"✓ {domain}" if is_selected else f"+ {domain}"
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

# Matching helper
def find_variable_column(df):
    for col in df.columns:
        if any(term in col.lower() for term in ["varname", "variable name", "var_name", "variable", "id"]):
            return col
    return df.columns[0] if not df.empty else None

var_col = find_variable_column(active_df)
filtered_df = active_df.copy()

if st.session_state.selected_domains and not filtered_df.empty and not mapping_df.empty and var_col:
    selected_rows = mapping_df[mapping_df["Domain"].isin(st.session_state.selected_domains)]
    selected_abbrevs = [
        str(abbrev).strip().upper()
        for abbrev in selected_rows["Variable Abbreviation"].dropna().tolist()
        if str(abbrev).strip()
    ]
    def matches_abbrev(val):
        if pd.isna(val):
            return False
        val_str = str(val).strip().upper()
        for prefix in ["EC.", "CC.", "EC_", "CC_"]:
            if val_str.startswith(prefix):
                val_str = val_str[len(prefix):]
                break

        for abbrev in selected_abbrevs:
            if (
                val_str.startswith(abbrev) or
                val_str.startswith(f"{abbrev}_") or
                val_str.startswith(f"{abbrev}-") or
                f"_{abbrev}" in val_str
            ):
                return True
        return False

    filtered_df = filtered_df[filtered_df[var_col].apply(matches_abbrev)]

st.markdown("<br>", unsafe_allow_html=True)
st.subheader(f"Matching Results ({len(filtered_df)} Questions Found in {active_group})")

if filtered_df.empty and st.session_state.selected_domains:
    st.info(f"No questions matched the selected domain abbreviation(s) in **{active_group}**.")
else:
    # Render table with auto-wrapping body text and uniform header styling
    st.table(filtered_df.drop_duplicates().reset_index(drop=True))