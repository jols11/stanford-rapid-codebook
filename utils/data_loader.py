import os
import re
import pandas as pd
import streamlit as st

EC_FILEPATH = "data/early_care_data.csv"
CC_FILEPATH = "data/child_care_data.csv"

def process_cadence_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Combines baseline and follow-up counts into a total count column and drops raw/week columns."""
    if df.empty:
        return df

    df = df.copy()

    # Find baseline and follow-up columns regardless of slight naming differences
    baseline_col = None
    followup_col = None
    for col in df.columns:
        col_lower = col.lower().strip()
        if "baseline" in col_lower and "time" in col_lower:
            baseline_col = col
        elif ("follow" in col_lower or "followup" in col_lower) and "time" in col_lower:
            followup_col = col

    # Combine baseline and follow-up into Total Times Asked
    b_series = pd.to_numeric(df[baseline_col], errors="coerce").fillna(0) if baseline_col else 0
    f_series = pd.to_numeric(df[followup_col], errors="coerce").fillna(0) if followup_col else 0
    
    if baseline_col or followup_col:
        df["Total Times Asked"] = (b_series + f_series).astype(int)

    # Columns to drop: baseline, follow-up, and all week columns to the right
    cols_to_drop = []
    if baseline_col:
        cols_to_drop.append(baseline_col)
    if followup_col:
        cols_to_drop.append(followup_col)

    for col in df.columns:
        col_lower = col.lower().strip()
        if any(w in col_lower for w in ["week", "wk", "wave"]):
            cols_to_drop.append(col)

    df = df.drop(columns=list(set(cols_to_drop)), errors="ignore")
    return df

@st.cache_data
def load_local_csv(filepath: str) -> pd.DataFrame:
    """Loads and cleans a local CSV file."""
    if not os.path.exists(filepath):
        st.error(f"⚠️ Could not find CSV file at path: `{filepath}`. Please ensure it exists in your project directory.")
        return pd.DataFrame()
        
    try:
        df = pd.read_csv(filepath)
        df.columns = df.columns.str.strip()
        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].astype(str).str.strip()
        
        df = process_cadence_columns(df)
        return df
    except Exception as e:
        st.error(f"❌ Error loading local file `{filepath}`: {e}")
        return pd.DataFrame()

def load_all_datasets():
    """Initializes EC and CC datasets in st.session_state."""
    if "ec_df" not in st.session_state or st.session_state.ec_df.empty:
        st.session_state.ec_df = load_local_csv(EC_FILEPATH)
    if "cc_df" not in st.session_state or st.session_state.cc_df.empty:
        st.session_state.cc_df = load_local_csv(CC_FILEPATH)

def get_active_dataframe() -> pd.DataFrame:
    """Returns the currently selected dataset group from st.session_state."""
    group = st.session_state.get("browse_dataset_group", "Early Care (EC)")
    if group == "Early Care (EC)":
        return st.session_state.get("ec_df", pd.DataFrame())
    return st.session_state.get("cc_df", pd.DataFrame())