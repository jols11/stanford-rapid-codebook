import os
import re
import pandas as pd
import streamlit as st

EC_FILEPATH = "data/early_care_data.csv"
CC_FILEPATH = "data/child_care_data.csv"
EC_YEARS_FILEPATH = "ec_years.csv"
CC_YEARS_FILEPATH = "cc_years.csv"


def find_column_by_keyword(df: pd.DataFrame, keywords: list) -> str:
    """Finds a column name in the DataFrame matching any of the given keywords."""
    for col in df.columns:
        col_lower = str(col).lower().strip()
        if any(kw in col_lower for kw in keywords):
            return col
    return None


def parse_column_metadata(col_name: str) -> dict:
    """Parses Month, Year, and Survey Type out of week column header names.

    Handles newlines (\n), multiline strings, and various year formats ('25,
    2025).
    """
    # Clean out newlines and extra spacing from multi-line headers
    col_str = str(col_name).replace("\n", " ").strip()

    # 1. Detect Survey Type (Baseline vs Follow up)
    survey_type = None
    if re.search(r"baseline", col_str, re.IGNORECASE):
        survey_type = "Baseline"
    elif re.search(r"follow[- ]*up", col_str, re.IGNORECASE):
        survey_type = "Follow up"

    # 2. Detect Month(s)
    matched_months = []
    month_names = [
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]
    short_to_full = {
        "Jan": "January",
        "Feb": "February",
        "Mar": "March",
        "Apr": "April",
        "May": "May",
        "Jun": "June",
        "Jul": "July",
        "Aug": "August",
        "Sep": "September",
        "Oct": "October",
        "Nov": "November",
        "Dec": "December",
    }

    for m in month_names:
        if re.search(r"(?i)\b" + m + r"\b", col_str):
            full_m = short_to_full.get(m[:3].capitalize(), m.capitalize())
            if full_m not in matched_months:
                matched_months.append(full_m)

    # 3. Detect Year (e.g. 2025, '25, 2021, '20)
    found_year = None
    year_match = re.search(r"(202[0-9]|\b2[0-9]\b|'2[0-9])", col_str)
    if year_match:
        yr = year_match.group(1).replace("'", "")
        found_year = "20" + yr if len(yr) == 2 else yr

    return {
        "column_name": col_name,
        "months": matched_months,
        "year": found_year,
        "type": survey_type,
    }


def resolve_filepath(primary_path: str) -> str:
    """Helper to locate files either in the root or inside the data/ folder."""
    if os.path.exists(primary_path):
        return primary_path
    filename = os.path.basename(primary_path)
    alt_path = os.path.join("data", filename)
    if os.path.exists(alt_path):
        return alt_path
    return primary_path


@st.cache_data(show_spinner=False)
def load_years_mapping(filepath: str) -> pd.DataFrame:
    """Loads ec_years.csv or cc_years.csv into cache with flexible path checks."""
    actual_path = resolve_filepath(filepath)
    if not os.path.exists(actual_path):
        return pd.DataFrame()
    try:
        df = pd.read_csv(actual_path, low_memory=False)
        df.columns = df.columns.str.strip()
        return df
    except Exception:
        return pd.DataFrame()


def process_cadence_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Combines baseline and follow-up counts into a total count column and drops raw/week columns."""
    if df.empty:
        return df

    df = df.copy()

    baseline_col = find_column_by_keyword(df, ["baseline"])
    followup_col = find_column_by_keyword(df, ["follow", "followup"])

    b_series = (
        pd.to_numeric(df[baseline_col], errors="coerce").fillna(0)
        if baseline_col
        else 0
    )
    f_series = (
        pd.to_numeric(df[followup_col], errors="coerce").fillna(0)
        if followup_col
        else 0
    )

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
    """High-performance replacement of Variable Names in Display Logic with Question text."""
    if df.empty:
        return df

    df = df.copy()

    var_col = find_column_by_keyword(
        df, ["variable name", "variable", "varname"]
    )
    question_col = find_column_by_keyword(df, ["question"])
    logic_col = find_column_by_keyword(df, ["display logic", "logic"])

    if not logic_col or not var_col or not question_col:
        return df

    var_to_question = {}

    def store_mapping(key: str, q_text: str):
        if (
            not key
            or not q_text
            or key.lower() == "nan"
            or q_text.lower() == "nan"
        ):
            return
        formatted_q = f'["{q_text}"]'
        for variant in [key, key.upper(), key.lower(), key.title()]:
            if variant not in var_to_question:
                var_to_question[variant] = formatted_q

    var_series = df[var_col].astype(str).str.strip()
    q_series = df[question_col].astype(str).str.strip()

    for raw_var, q_text in zip(var_series, q_series):
        store_mapping(raw_var, q_text)

    base_pattern = re.compile(r"^([A-Za-z0-9]+[\._][0-9]+)")
    for raw_var, q_text in zip(var_series, q_series):
        match = base_pattern.match(raw_var)
        if match:
            store_mapping(match.group(1), q_text)

    if not var_to_question:
        return df

    sorted_keys = sorted(var_to_question.keys(), key=len, reverse=True)

    combined_pattern = re.compile(
        r"(?<![A-Za-z0-9_])("
        + "|".join(map(re.escape, sorted_keys))
        + r")(?![A-Za-z0-9_])"
    )

    def fast_replace(cell_value):
        if (
            pd.isna(cell_value)
            or not str(cell_value).strip()
            or str(cell_value).lower() == "nan"
        ):
            return cell_value
        return combined_pattern.sub(
            lambda m: var_to_question[m.group(0)], str(cell_value)
        )

    df[logic_col] = df[logic_col].apply(fast_replace)
    return df


@st.cache_data(show_spinner=False)
def load_local_csv(filepath: str) -> pd.DataFrame:
    """Loads CSV and transforms Display Logic with Streamlit caching."""
    actual_path = resolve_filepath(filepath)
    if not os.path.exists(actual_path):
        st.error(f"⚠️ Could not find CSV file path: `{filepath}`.")
        return pd.DataFrame()

    try:
        df = pd.read_csv(actual_path, low_memory=False)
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
    """Loads main datasets and cadence metadata into session state."""
    if "ec_df" not in st.session_state or st.session_state.ec_df.empty:
        st.session_state.ec_df = load_local_csv(EC_FILEPATH)

    if "cc_df" not in st.session_state or st.session_state.cc_df.empty:
        st.session_state.cc_df = load_local_csv(CC_FILEPATH)

    if (
        "ec_years_df" not in st.session_state
        or st.session_state.ec_years_df.empty
    ):
        st.session_state.ec_years_df = load_years_mapping(EC_YEARS_FILEPATH)

    if (
        "cc_years_df" not in st.session_state
        or st.session_state.cc_years_df.empty
    ):
        st.session_state.cc_years_df = load_years_mapping(CC_YEARS_FILEPATH)


def get_active_dataframe() -> pd.DataFrame:
    """Returns the currently selected dataset group from st.session_state."""
    group = st.session_state.get("browse_dataset_group", "Early Care (EC)")
    if group == "Early Care (EC)":
        return st.session_state.get("ec_df", pd.DataFrame())
    return st.session_state.get("cc_df", pd.DataFrame())


def get_active_years_dataframe() -> pd.DataFrame:
    """Returns the matching cadence/years dataframe for filtering."""
    group = st.session_state.get("browse_dataset_group", "Early Care (EC)")
    if group == "Early Care (EC)":
        return st.session_state.get("ec_years_df", pd.DataFrame())
    return st.session_state.get("cc_years_df", pd.DataFrame())