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
    Looks ONLY at 'Display Logic', 'Variable Name', and 'Question' columns.
    Replaces any instance of Variable Name (HEALTH.001, Health.002, etc.) in Display Logic
    with the corresponding text from the Question column.
    """
    if df.empty:
        return df

    df = df.copy()

    # Exact 3 target columns
    var_col = find_column_by_keyword(df, ["variable name", "variable", "varname"])
    question_col = find_column_by_keyword(df, ["question"])
    logic_col = find_column_by_keyword(df, ["display logic", "logic"])

    if not logic_col or not var_col or not question_col:
        return df

    var_to_question = {}

    # Step 1: Pass over the ENTIRE dataframe to map root variable codes to Question wording
    for _, row in df.iterrows():
        raw_var = str(row[var_col]).strip()
        q_text = str(row[question_col]).strip()

        if raw_var and raw_var.lower() != "nan" and q_text and q_text.lower() != "nan":
            formatted_q = f'["{q_text}"]'

            # Store the exact code
            var_to_question[raw_var] = formatted_q

            # Extract base ID (e.g. HEALTH.001 from HEALTH.001.a.2_997)
            # Match pattern up to main question number (e.g. HEALTH.001 or Health.002)
            base_match = re.match(r'^([A-Za-z0-9]+[\._][0-9]+)', raw_var)
            if base_match:
                base_code = base_match.group(1)
                # Only set if base_code isn't already mapped, or if current q_text is shorter/ cleaner
                if base_code not in var_to_question:
                    var_to_question[base_code] = formatted_q

            # Add uppercase, lowercase, and title case variations for maximum coverage
            var_to_question[raw_var.upper()] = formatted_q
            var_to_question[raw_var.lower()] = formatted_q
            var_to_question[raw_var.title()] = formatted_q

            if base_match:
                b_code = base_match.group(1)
                var_to_question[b_code.upper()] = formatted_q
                var_to_question[b_code.lower()] = formatted_q
                var_to_question[b_code.title()] = formatted_q

    # Sort keys by length descending so sub-codes/longer variables match before root codes
    sorted_vars = sorted(var_to_question.keys(), key=len, reverse=True)

    # Step 2: Perform fast string replacements in Display Logic column
    def transform_cell(val):
        if pd.isna(val) or not str(val).strip() or str(val).lower() == "nan":
            return val

        cell_text = str(val)

        for var_key in sorted_vars:
            if var_key in cell_text:
                cell_text = cell_text.replace(var_key, var_to_question[var_key])

        return cell_text

    df[logic_col] = df[logic_col].apply(transform_cell)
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