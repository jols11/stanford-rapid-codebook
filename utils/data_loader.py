import os
import re
import pandas as pd
import streamlit as st

EC_FILEPATH = "data/early_care_data.csv"
CC_FILEPATH = "data/child_care_data.csv"

def find_column_by_keyword(df: pd.DataFrame, keywords: list) -> str:
    """Finds a column name in the DataFrame matching any of the given keywords."""
    for col in df.columns:
        col_lower = str(col).lower().strip()
        if any(kw in col_lower for kw in keywords):
            return col
    return None

def process_cadence_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Combines baseline and follow-up counts into a total count column and drops raw/week columns."""
    if df.empty:
        return df

    df = df.copy()

    baseline_col = find_column_by_keyword(df, ["baseline"])
    followup_col = find_column_by_keyword(df, ["follow", "followup"])

    b_series = pd.to_numeric(df[baseline_col], errors="coerce").fillna(0) if baseline_col else 0
    f_series = pd.to_numeric(df[followup_col], errors="coerce").fillna(0) if followup_col else 0
    
    if baseline_col or followup_col:
        df["Total Times Asked"] = (b_series + f_series).astype(int)

    cols_to_drop = []
    if baseline_col:
        cols_to_drop.append(baseline_col)
    if followup_col:
        cols_to_drop.append(followup_col)

    for col in df.columns:
        col_lower = str(col).lower().strip()
        if any(w in col_lower for w in ["week", "wk", "wave"]):
            cols_to_drop.append(col)

    df = df.drop(columns=list(set(cols_to_drop)), errors="ignore")
    return df

def replace_display_logic_variables(df: pd.DataFrame) -> pd.DataFrame:
    """
    High-performance replacement of Variable Names in Display Logic with Question text.
    Uses vectorized operations and single-pass compiled regex.
    """
    if df.empty:
        return df

    df = df.copy()

    var_col = find_column_by_keyword(df, ["variable name", "variable", "varname"])
    question_col = find_column_by_keyword(df, ["question"])
    logic_col = find_column_by_keyword(df, ["display logic", "logic"])

    if not logic_col or not var_col or not question_col:
        return df

    var_to_question = {}

    def store_mapping(key: str, q_text: str):
        if not key or not q_text or key.lower() == "nan" or q_text.lower() == "nan":
            return
        formatted_q = f'["{q_text}"]'
        # Priority rule: Primary parent keys do NOT get overwritten by sub-variable text
        for variant in [key, key.upper(), key.lower(), key.title()]:
            if variant not in var_to_question:
                var_to_question[variant] = formatted_q

    # PASS 1: High-speed vectorized zip over primary rows
    var_series = df[var_col].astype(str).str.strip()
    q_series = df[question_col].astype(str).str.strip()
    
    for raw_var, q_text in zip(var_series, q_series):
        store_mapping(raw_var, q_text)

    # PASS 2: Store base codes (e.g. HEALTH.001) for parent matching if missing
    base_pattern = re.compile(r'^([A-Za-z0-9]+[\._][0-9]+)')
    for raw_var, q_text in zip(var_series, q_series):
        match = base_pattern.match(raw_var)
        if match:
            store_mapping(match.group(1), q_text)

    if not var_to_question:
        return df

    # Sort keys by length descending to replace longer variable codes before shorter ones
    sorted_keys = sorted(var_to_question.keys(), key=len, reverse=True)
    
    # Compile a single regex pattern for all keys with word boundaries to avoid inner-word corruption
    combined_pattern = re.compile(
        r'(?<![A-Za-z0-9_])(' + '|'.join(map(re.escape, sorted_keys)) + r')(?![A-Za-z0-9_])'
    )

    def fast_replace(cell_value):
        if pd.isna(cell_value) or not str(cell_value).strip() or str(cell_value).lower() == "nan":
            return cell_value
        return combined_pattern.sub(lambda m: var_to_question[m.group(0)], str(cell_value))

    df[logic_col] = df[logic_col].apply(fast_replace)
    return df

@st.cache_data(show_spinner=False)
def load_local_csv(filepath: str) -> pd.DataFrame:
    """Loads CSV and transforms Display Logic with Streamlit caching to keep page fast."""
    if not os.path.exists(filepath):
        st.error(f"⚠️ Could not find CSV file path: `{filepath}`.")
        return pd.DataFrame()
        
    try:
        df = pd.read_csv(filepath)
        df.columns = df.columns.str.strip()
        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].astype(str).str.strip()
        
        df = process_cadence_columns(df)
        df = replace_display_logic_variables(df)
        return df
    except Exception as e:
        st.error(f"❌ Error loading local file `{filepath}`: {e}")
        return pd.DataFrame()

def display_cache_notice():
    """Renders the clear-cache instructions box directly above your table view."""
    st.info(
        "💡 **Note:** If you don't see updated question text in the *Display Logic* column, "
        "click the **`⋮`** menu in the top-right corner and select **Clear cache**, then refresh the page."
    )

def load_all_datasets():
    """Loads datasets into session state using cached function."""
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