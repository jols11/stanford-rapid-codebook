import streamlit as st
import pandas as pd
from utils.data_loader import load_all_datasets, get_active_dataframe
from ai.embeddings import search_semantic, get_related_questions

st.set_page_config(
    page_title="AI Explorer - Stanford RAPID Codebook",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load data
load_all_datasets()
active_df = get_active_dataframe()

# -----------------------------------------------------------------------------
# 1. CUSTOM STYLING (Stanford Red Accent + Off-White Palette + Soft Pink Hovers)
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
        margin-bottom: 12px !important;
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

    /* Global Button Hover Effect */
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

    div.stButton > button:hover * {
        color: #FFFFFF !important;
    }

    /* Horizontal Navigation Bar */
    div[data-testid="stHorizontalBlock"] { margin-bottom: 8px !important; }

    div[data-testid="stHorizontalBlock"] .stButton > button {
        padding: 10px 18px !important;
        font-size: 0.92rem !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02) !important;
        white-space: nowrap !important;
    }

    /* Tab Headers Custom Styling */
    button[data-baseweb="tab"] {
        font-weight: 600 !important;
        font-size: 1rem !important;
        color: #64748B !important;
    }
    button[aria-selected="true"] {
        color: #8C1515 !important;
        border-bottom-color: #8C1515 !important;
    }
</style>
""", unsafe_allow_html=True)

# Hero Banner
st.markdown("""
<div class="hero-container">
    <div class="top-pill">Stanford RAPID Survey Project</div>
    <div class="hero-title">AI Explorer & Smart Search</div>
    <div class="hero-subtitle">Discover questions conversationally, find related question matches, and track follow-up history.</div>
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

st.markdown("<br>", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. FEATURE TABS
# -----------------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "Conversational Semantic Search", 
    "Related Questions Lookup", 
    "Follow-Up & Recency History"
])

# -----------------------------------------------------------------------------
# TAB 1: Conversational / Semantic Search
# -----------------------------------------------------------------------------
with tab1:
    st.subheader("Conversational Question Search")
    st.caption("Ask questions or describe topics in plain English when you don't know the exact ID or domain tags.")
    
    conv_query = st.text_input(
        "What concepts or questions are you searching for?",
        placeholder="e.g., How are parents feeling about inflation, food prices, and diaper shortages?",
        key="conv_search_input"
    )
    
    if conv_query:
        with st.spinner("Searching across all survey questions..."):
            semantic_results = search_semantic(conv_query, active_df, text_column="Question", top_n=15)
        
        st.markdown(f"### Top Matches for: *\"{conv_query}\"*")
        if not semantic_results.empty:
            st.dataframe(
                semantic_results[["Variable Name", "Question", "Similarity Score", "Display Logic"]],
                use_container_width=True
            )
        else:
            st.info("No close semantic matches found. Try rephrasing your search query.")

# -----------------------------------------------------------------------------
# TAB 2: Related Questions Lookup (Paste Question Bar)
# -----------------------------------------------------------------------------
with tab2:
    st.subheader("Find Related Questions")
    st.caption("Paste an existing question text to discover all other questions with similar wording or themes.")
    
    pasted_question = st.text_area(
        "Paste Question Text Here:",
        placeholder="e.g., Listed below are events and experiences that parents with young children have shared with us...",
        height=100,
        key="pasted_q_input"
    )
    
    top_k = st.slider("Number of related questions to return:", min_value=3, max_value=20, value=5)
    
    if pasted_question.strip():
        with st.spinner("Finding related questions..."):
            related_results = get_related_questions(pasted_question, active_df, text_column="Question", top_n=top_k)
        
        st.markdown("### 🔗 Closely Related Survey Questions")
        if not related_results.empty:
            for idx, row in related_results.iterrows():
                with st.expander(f"[{row['Similarity Score']}% Match] {row['Variable Name']}: {row['Question'][:90]}..."):
                    st.write(f"**Variable ID:** `{row['Variable Name']}`")
                    st.write(f"**Full Question Text:** {row['Question']}")
                    if "Display Logic" in row:
                        st.write(f"**Display Logic:** {row['Display Logic']}")
                    if "# of times asked in follow-up" in row:
                        st.write(f"**Follow-up Count:** {row['# of times asked in follow-up']}")
        else:
            st.info("No related questions found. Ensure the dataset is loaded properly.")

# -----------------------------------------------------------------------------
# TAB 3: Follow-Up & Recency History
# -----------------------------------------------------------------------------
with tab3:
    st.subheader("Follow-Up Frequency & Recency Explorer")
    st.caption("Filter questions based on how frequently or recently they were asked in survey follow-up waves.")
    
    # Identify follow-up column names dynamically
    followup_col = None
    for col in active_df.columns:
        if "follow" in col.lower() or "times asked" in col.lower():
            followup_col = col
            break
            
    col_a, col_b = st.columns(2)
    with col_a:
        filter_mode = st.radio(
            "Filter Questions By:", 
            ["Asked in Baseline", "Asked in Follow-up Waves", "All Questions"]
        )
        
    with col_b:
        min_followups = st.number_input("Minimum number of times asked in follow-ups:", min_value=0, value=1)

    filtered_history_df = active_df.copy()
    
    if followup_col and followup_col in filtered_history_df.columns:
        # Clean follow-up column to numeric
        filtered_history_df["_followup_num"] = pd.to_numeric(
            filtered_history_df[followup_col].astype(str).str.extract(r'(\d+)')[0], 
            errors='coerce'
        ).fillna(0)

        if filter_mode == "Asked in Follow-up Waves":
            filtered_history_df = filtered_history_df[filtered_history_df["_followup_num"] >= min_followups]
        elif filter_mode == "Asked in Baseline":
            baseline_col = [c for c in active_df.columns if "baseline" in c.lower()]
            if baseline_col:
                filtered_history_df = filtered_history_df[filtered_history_df[baseline_col[0]].notna()]

        st.markdown(f"### Matching Questions ({len(filtered_history_df)} Found)")
        display_cols = [c for c in ["Variable Name", "Question", followup_col, "Notes"] if c in filtered_history_df.columns]
        st.dataframe(filtered_history_df[display_cols], use_container_width=True)
    else:
        st.dataframe(active_df, use_container_width=True)