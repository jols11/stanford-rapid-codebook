import calendar
import os
import re
import pandas as pd
import streamlit as st
from utils.data_loader import load_all_datasets, get_active_dataframe, get_active_years_dataframe


# ==========================================
# 1. PAGE CONFIG & STYLES
# ==========================================
st.set_page_config(
    page_title="Advanced Search - Stanford RAPID Codebook",
    layout="wide",
    initial_sidebar_state="collapsed",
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
    /* -------------------------------------------------------------------------
       TABLE & UNIFORM COMPACT HEADER STYLING (WITH FROZEN HEADERS)
    ------------------------------------------------------------------------- */
    /* Container fix to allow sticky positioning inside Streamlit */
    /* -------------------------------------------------------------------------
       TABLE WRAPPER FOR SCROLLING + FROZEN HEADER
    ------------------------------------------------------------------------- */
    /* 1. Wrap st.table inside a scrollable box */
    div[data-testid="stTable"] {
        max-height: 70vh !important;
        overflow-y: auto !important;
        overflow-x: auto !important;
        border-radius: 12px !important;
        border: 1px solid #EFEAE1 !important;
    }

    /* 2. Fix border bug that breaks sticky positioning */
    div[data-testid="stTable"] table {
        width: 100% !important;
        border-collapse: separate !important;
        border-spacing: 0 !important;
        background-color: #FFFFFF !important;
        border: none !important;
    }

    /* 3. Freeze top header row */
    div[data-testid="stTable"] th {
        position: sticky !important;
        top: 0 !important;
        z-index: 100 !important;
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
        box-shadow: 0 2px 4px -1px rgba(0, 0, 0, 0.08) !important;
    }

    /* 4. Force full text wrapping in body cells (matches 2nd image) */
    div[data-testid="stTable"] td {
        white-space: normal !important;
        word-break: break-word !important;
        overflow-wrap: break-word !important;
        vertical-align: top !important;
        padding: 12px 14px !important;
        font-size: 0.88rem !important;
        color: #334155 !important;
        border-bottom: 1px solid #F1F5F9 !important;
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

    /* Search Inputs & Select Widgets */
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

    /* Selectbox Styling */
    div[data-baseline="true"], div[data-testid="stSelectbox"] > div {
        background-color: #FAF7F2 !important;
        border-radius: 8px !important;
    }

    div[data-testid="stSelectbox"] div[role="button"] {
        background-color: #FAF7F2 !important;
        border: 1px solid #D88C9A !important;
        border-radius: 8px !important;
        color: #1E293B !important;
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

st.markdown(
    """
<style>
[data-testid="stSidebar"] { display: none !important; }
.block-container { padding-top: 2rem !important; }
</style>
""",
    unsafe_allow_html=True,
)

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
# ==========================================
# 2. LOAD DATA & GROUP SELECT
# ==========================================
load_all_datasets()
st.markdown("### Dataset Grouping")

if "browse_dataset_group" not in st.session_state:
    st.session_state.browse_dataset_group = "Early Care (EC)"

col_ec, col_cc, _ = st.columns([1.5, 1.5, 7])
with col_ec:
    if st.button("Early Care (EC)", key="btn_ec"):
        st.session_state.browse_dataset_group = "Early Care (EC)"
        st.rerun()
with col_cc:
    if st.button("Child Care (CC)", key="btn_cc"):
        st.session_state.browse_dataset_group = "Child Care (CC)"
        st.rerun()

df = get_active_dataframe()
years_df = get_active_years_dataframe()

# ==========================================
# 3. ALWAYS-VISIBLE DIAGNOSTIC DEBUGGER
# ==========================================
# st.warning("🚨 DIAGNOSTIC SYSTEM CHECK")
# d_col1, d_col2, d_col3 = st.columns(3)
# with d_col1:
#     st.metric("Main File Rows", len(df) if df is not None else 0)
# with d_col2:
#     st.metric(
#         "Cadence (Years) File Rows", len(years_df) if years_df is not None else 0
#     )
# with d_col3:
#     st.metric(
#         "Cadence Columns Count",
#         len(years_df.columns) if years_df is not None else 0,
#     )

# ==========================================
# 4. FILTER INPUTS
# ==========================================
survey_type_options = ["All", "Baseline", "Follow up"]
month_options = ["All"] + list(calendar.month_name)[1:]
year_options = ["All"] + [str(y) for y in range(2020, 2027)]

c1, c2, c3 = st.columns(3)
with c1:
    selected_survey_type = st.selectbox(
        "Survey Type", options=survey_type_options
    )
with c2:
    selected_month = st.selectbox("Month", options=month_options)
with c3:
    selected_year = st.selectbox("Year", options=year_options)

search_query = st.text_input(
    "Enter keywords (e.g., stress, child care, income):", ""
)

# Search / Filter Trigger Button
search_clicked = st.button("Search / Apply Filters", type="primary")

# ==========================================
# 5. FILTERING LOGIC
# ==========================================
if df is None or df.empty:
    st.error("⚠️ Main dataset is empty or not loaded.")
else:
    # Initialize or update session state for filtered data when button is clicked
    if search_clicked or "filtered_search_df" not in st.session_state:
        with st.spinner("Filtering questions..."):
            active_df = df.copy()

            # Find Variable Name column in Main CSV
            var_col_main = active_df.columns[0]
            for c in active_df.columns:
                if c.strip().lower() in [
                    "variable name",
                    "variable_name",
                    "variable",
                    "varname",
                    "var",
                ]:
                    var_col_main = c
                    break

            # If cadence/date filters are selected
            if (
                years_df is not None
                and not years_df.empty
                and (
                    selected_survey_type != "All"
                    or selected_month != "All"
                    or selected_year != "All"
                )
            ):

                var_col_years = years_df.columns[0]
                week_cols = [c for c in years_df.columns if c != var_col_years]

                matched_cols = []
                for col in week_cols:
                    col_clean = str(col).replace("\n", " ").strip()

                    # Type match
                    t_ok = True
                    if selected_survey_type == "Baseline":
                        t_ok = bool(
                            re.search(r"baseline", col_clean, re.IGNORECASE)
                        )
                    elif selected_survey_type in ["Follow up", "Follow-Up"]:
                        t_ok = bool(
                            re.search(
                                r"follow[- ]*up", col_clean, re.IGNORECASE
                            )
                        )

                    # Month match
                    m_ok = True
                    if selected_month != "All":
                        m_ok = bool(
                            re.search(
                                r"\b" + selected_month[:3] + r"[a-z]*\b",
                                col_clean,
                                re.IGNORECASE,
                            )
                        )

                    # Year match
                    y_ok = True
                    if selected_year != "All":
                        short_yr = selected_year[-2:]
                        y_ok = bool(
                            re.search(
                                r"20"
                                + short_yr
                                + r"|'"
                                + short_yr
                                + r"|\b"
                                + short_yr
                                + r"\b",
                                col_clean,
                            )
                        )

                    if t_ok and m_ok and y_ok:
                        matched_cols.append(col)

                if matched_cols:
                    has_x = (
                        years_df[matched_cols]
                        .astype(str)
                        .apply(
                            lambda col_series: col_series.str.strip()
                            .str.lower()
                            .eq("x"),
                            axis=0,
                        )
                        .any(axis=1)
                    )

                    cadence_vars = set(
                        years_df.loc[has_x, var_col_years]
                        .dropna()
                        .astype(str)
                        .str.strip()
                        .str.lower()
                        .unique()
                    )

                    main_vars = (
                        active_df[var_col_main]
                        .astype(str)
                        .str.strip()
                        .str.lower()
                    )
                    active_df = active_df[main_vars.isin(cadence_vars)]
                else:
                    active_df = active_df.iloc[0:0]

            # Keyword search filter
            if search_query.strip():
                q = search_query.lower().strip()
                search_mask = active_df.apply(
                    lambda row: row.astype(str)
                    .str.lower()
                    .str.contains(q, regex=False)
                    .any(),
                    axis=1,
                )
                active_df = active_df[search_mask]

            st.session_state.filtered_search_df = active_df

    # Display results stored in session_state
    display_df = st.session_state.get("filtered_search_df", df)
    st.subheader(f"Filtered Results ({len(display_df)} questions showing)")
    st.table(display_df.reset_index(drop=True))
