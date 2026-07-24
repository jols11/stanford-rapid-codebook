import os
import pandas as pd
import streamlit as st

EC_FILEPATH = "data/early_care_data.csv"
CC_FILEPATH = "data/child_care_data.csv"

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
    """Returns the DataFrame matching the active dataset toggle."""
    load_all_datasets()
    group = st.session_state.get("browse_dataset_group", "Early Care (EC)")
    return st.session_state.ec_df if group == "Early Care (EC)" else st.session_state.cc_df