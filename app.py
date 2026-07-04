import json
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats


st.set_page_config(
    page_title="DataOps Studio",
    page_icon="DS",
    layout="wide",
    initial_sidebar_state="expanded",
)


PRIMARY = "#0f766e"
ACCENT = "#b45309"
INK = "#172033"
BG = "#f7f8fb"


st.markdown(
    f"""
    <style>
    .stApp {{ background: {BG}; color: {INK}; }}
    section[data-testid="stSidebar"] {{ background: #ffffff; border-right: 1px solid #e5e7eb; }}
    div[data-testid="stMetric"] {{
        background: #ffffff;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 14px 16px;
    }}
    .block-container {{ padding-top: 1.5rem; padding-bottom: 2rem; }}
    h1, h2, h3 {{ letter-spacing: 0; }}
    .status-pill {{
        display: inline-block;
        padding: 0.22rem 0.55rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
        background: #e6f4f1;
        color: {PRIMARY};
    }}
    .recommendation {{
        background: #ffffff;
        border-left: 4px solid {ACCENT};
        border-radius: 8px;
        padding: 0.8rem 1rem;
        margin-bottom: 0.65rem;
        border-top: 1px solid #e5e7eb;
        border-right: 1px solid #e5e7eb;
        border-bottom: 1px solid #e5e7eb;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def sample_dataset() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "customer_id": ["C001", "C002", "C003", "C004", "C005", "C006", "C007", "C008", "C008", "C009"],
            "name": ["Ada", "Grace", "Katherine", "Alan", "Dorothy", "John", "Jane", "Jane", "Jane", "Mary"],
            "email": [
                "ada@example.com",
                "grace@example.com",
                "katherine@example.com",
                "alan.example.com",
                "dorothy@example.com",
                "john@example.com",
                "jane@example.com",
                "jane@example.com",
                "jane@example.com",
                None,
            ],
            "age": [37, 85, 104, 41, 98, -3, 29, 29, 29, 101],
            "salary": [98000, 125000, 118000, np.nan, 102000, 45000, 0, 0, 0, 111000],
            "signup_date": [
                "2024-01-14",
                "2023-11-02",
                "2022-07-09",
                "-2099-01-01",
                "2023-03-21",
                "2024-04-12",
                "2024-05-19",
                "2024-05-19",
                "2024-05-19",
                "2021-10-25",
            ],
            "segment": ["Enterprise", "Enterprise", "Public", "Research", "Public", "SMB", "SMB", "SMB", "SMB", "Public"],
            "churned": [0, 0, 0, 1, 0, 1, 0, 0, 0, 0],
        }
    )


def read_uploaded_file(uploaded_file) -> pd.DataFrame:
    suffix = uploaded_file.name.lower().split(".")[-1]
    if suffix == "csv":
        return pd.read_csv(uploaded_file)
    if suffix in {"xlsx", "xls"}:
        return pd.read_excel(uploaded_file)
    if suffix == "json":
        return pd.read_json(uploaded_file)
    raise ValueError("Unsupported file type.")


def detect_mixed_types(series: pd.Series) -> bool:
    non_null = series.dropna()
    if non_null.empty:
        return False
    type_names = non_null.map(lambda value: type(value).__name__).nunique()
    return type_names > 1


def numeric_columns(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(include=[np.number]).columns.tolist()


def categorical_columns(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(exclude=[np.number]).columns.tolist()


def possible_date_columns(df: pd.DataFrame) -> list[str]:
    candidates = []
    for col in df.columns:
        name_hint = any(token in col.lower() for token in ["date", "time", "created", "updated", "signup"])
        if name_hint or df[col].dtype == "object":
            parsed = pd.to_datetime(df[col], errors="coerce")
            if parsed.notna().mean() >= 0.5:
                candidates.append(col)
    return candidates


def assess_quality(df: pd.DataFrame) -> tuple[dict, list[dict], pd.DataFrame]:
    row_count, col_count = df.shape
    total_cells = max(row_count * col_count, 1)
    missing_cells = int(df.isna().sum().sum())
    missing_pct = missing_cells / total_cells
    duplicate_rows = int(df.duplicated().sum())
    duplicate_cols = int(df.T.duplicated().sum())
    constants = [col for col in df.columns if df[col].nunique(dropna=False) <= 1]
    high_cardinality = [
        col for col in categorical_columns(df)
        if row_count > 0 and df[col].nunique(dropna=True) / row_count > 0.8 and df[col].nunique(dropna=True) > 20
    ]
    mixed_type_cols = [col for col in df.columns if detect_mixed_types(df[col])]
    date_issues = {}
    for col in possible_date_columns(df):
        parsed = pd.to_datetime(df[col], errors="coerce")
        invalid_count = int(parsed.isna().sum() - df[col].isna().sum())
        future_count = int((parsed > pd.Timestamp.today()).sum())
        if invalid_count or future_count:
            date_issues[col] = {"invalid": invalid_count, "future": future_count}

    outliers = {}
    for col in numeric_columns(df):
        series = pd.to_numeric(df[col], errors="coerce").dropna()
        if len(series) >= 8:
            z = np.abs(stats.zscore(series, nan_policy="omit"))
            count = int(np.sum(z > 3))
            if count:
                outliers[col] = count

    imbalance = {}
    for col in df.columns:
        unique = df[col].dropna().nunique()
        if 1 < unique <= 10 and len(df[col].dropna()) > 0:
            top_share = float(df[col].value_counts(normalize=True).iloc[0])
            if top_share >= 0.85:
                imbalance[col] = top_share

    penalties = {
        "missing": min(30, missing_pct * 100 * 0.65),
        "duplicates": min(18, (duplicate_rows / max(row_count, 1)) * 100 * 0.55),
        "duplicate_columns": min(8, duplicate_cols * 4),
        "constant_variables": min(10, len(constants) * 2.5),
        "high_cardinality": min(8, len(high_cardinality) * 2),
        "mixed_types": min(8, len(mixed_type_cols) * 3),
        "date_issues": min(8, sum(v["invalid"] + v["future"] for v in date_issues.values()) * 1.5),
        "outliers": min(10, sum(outliers.values()) * 1.25),
        "imbalance": min(8, len(imbalance) * 2),
    }
    score = int(round(max(0, 100 - sum(penalties.values()))))

    issues = []
    issue_specs = [
        ("Missing values", missing_cells, "Fill, drop, or explain missing observations."),
        ("Duplicate records", duplicate_rows, "Remove duplicate records before modeling."),
        ("Duplicate columns", duplicate_cols, "Drop repeated fields to reduce noise."),
        ("Constant variables", len(constants), "Remove variables with no analytical signal."),
        ("High-cardinality variables", len(high_cardinality), "Review ID-like categorical fields before encoding."),
        ("Mixed data types", len(mixed_type_cols), "Standardize column types."),
        ("Invalid or future dates", sum(v["invalid"] + v["future"] for v in date_issues.values()), "Parse dates and investigate impossible values."),
        ("Numeric outliers", sum(outliers.values()), "Review extreme values before treating them."),
        ("Class imbalance", len(imbalance), "Use stratified evaluation or resampling where needed."),
    ]
    for name, count, action in issue_specs:
        if count:
            issues.append({"Issue": name, "Count": count, "Recommended action": action})

    column_profile = pd.DataFrame(
        {
            "column": df.columns,
            "dtype": [str(df[col].dtype) for col in df.columns],
            "missing": [int(df[col].isna().sum()) for col in df.columns],
            "missing_pct": [round(float(df[col].isna().mean() * 100), 2) for col in df.columns],
            "unique": [int(df[col].nunique(dropna=True)) for col in df.columns],
            "example": [str(df[col].dropna().iloc[0]) if df[col].dropna().shape[0] else "" for col in df.columns],
        }
    )

    metrics = {
        "score": score,
        "rows": row_count,
        "columns": col_count,
        "missing_pct": missing_pct,
        "duplicate_rows": duplicate_rows,
        "duplicate_columns": duplicate_cols,
        "constants": constants,
        "high_cardinality": high_cardinality,
        "mixed_type_cols": mixed_type_cols,
        "date_issues": date_issues,
        "outliers": outliers,
        "imbalance": imbalance,
        "penalties": penalties,
    }
    return metrics, issues, column_profile


def automated_cleaning(df: pd.DataFrame, options: dict) -> tuple[pd.DataFrame, list[str]]:
    cleaned = df.copy()
    log = []
    if options.get("drop_duplicates"):
        before = len(cleaned)
        cleaned = cleaned.drop_duplicates()
        log.append(f"Removed {before - len(cleaned)} duplicate records.")

    if options.get("trim_text"):
        for col in categorical_columns(cleaned):
            cleaned[col] = cleaned[col].astype("string").str.strip()
        log.append("Trimmed leading and trailing whitespace in text columns.")

    if options.get("parse_dates"):
        for col in possible_date_columns(cleaned):
            parsed = pd.to_datetime(cleaned[col], errors="coerce")
            if parsed.notna().sum() > 0:
                cleaned[col] = parsed
                log.append(f"Parsed {col} as datetime.")

    if options.get("impute_missing"):
        for col in cleaned.columns:
            missing_before = int(cleaned[col].isna().sum())
            if missing_before == 0:
                continue
            if pd.api.types.is_numeric_dtype(cleaned[col]):
                fill_value = cleaned[col].median()
            elif pd.api.types.is_datetime64_any_dtype(cleaned[col]):
                fill_value = cleaned[col].dropna().median()
            else:
                mode = cleaned[col].mode(dropna=True)
                fill_value = mode.iloc[0] if not mode.empty else "Unknown"
            cleaned[col] = cleaned[col].fillna(fill_value)
            log.append(f"Imputed {missing_before} missing values in {col}.")

    if options.get("standardize_categories"):
        for col in categorical_columns(cleaned):
            if cleaned[col].nunique(dropna=True) <= 50:
                cleaned[col] = cleaned[col].astype("string").str.strip().str.title()
        log.append("Standardized low-cardinality category labels.")

    if options.get("cap_outliers"):
        for col in numeric_columns(cleaned):
            q1 = cleaned[col].quantile(0.25)
            q3 = cleaned[col].quantile(0.75)
            iqr = q3 - q1
            if pd.notna(iqr) and iqr > 0:
                low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
                before = cleaned[col].copy()
                cleaned[col] = cleaned[col].clip(low, high)
                changed = int((before != cleaned[col]).sum())
                if changed:
                    log.append(f"Capped {changed} outlier values in {col}.")

    return cleaned, log or ["No cleaning steps were applied."]


def transform_data(df: pd.DataFrame, options: dict) -> tuple[pd.DataFrame, list[str]]:
    transformed = df.copy()
    log = []
    selected_numeric = options.get("numeric_columns", [])
    if options.get("standardize") and selected_numeric:
        for col in selected_numeric:
            std = transformed[col].std(ddof=0)
            if std and pd.notna(std):
                transformed[f"{col}_zscore"] = (transformed[col] - transformed[col].mean()) / std
        log.append("Created z-score standardized numeric features.")

    if options.get("normalize") and selected_numeric:
        for col in selected_numeric:
            min_value = transformed[col].min()
            span = transformed[col].max() - min_value
            if span and pd.notna(span):
                transformed[f"{col}_minmax"] = (transformed[col] - min_value) / span
        log.append("Created min-max normalized numeric features.")

    for col in options.get("date_columns", []):
        parsed = pd.to_datetime(transformed[col], errors="coerce")
        transformed[f"{col}_year"] = parsed.dt.year
        transformed[f"{col}_month"] = parsed.dt.month
        transformed[f"{col}_dayofweek"] = parsed.dt.dayofweek
        log.append(f"Extracted date features from {col}.")

    encode_columns = options.get("encode_columns", [])
    if encode_columns:
        transformed = pd.get_dummies(transformed, columns=encode_columns, dummy_na=False, drop_first=False)
        log.append(f"One-hot encoded {len(encode_columns)} categorical column(s).")

    return transformed, log or ["No transformation steps were applied."]


def validate_rules(df: pd.DataFrame, rules: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    results = []
    failed_frames = []
    for rule in rules:
        column = rule["column"]
        op = rule["operator"]
        value = rule["value"]
        if column not in df.columns:
            continue
        series = df[column]
        if op in {">", ">=", "<", "<=", "==", "!="}:
            compare_value = pd.to_numeric(pd.Series([value]), errors="coerce").iloc[0]
            left = pd.to_numeric(series, errors="coerce")
            if op == ">":
                passed = left > compare_value
            elif op == ">=":
                passed = left >= compare_value
            elif op == "<":
                passed = left < compare_value
            elif op == "<=":
                passed = left <= compare_value
            elif op == "==":
                passed = left == compare_value
            else:
                passed = left != compare_value
        elif op == "required":
            passed = series.notna() & (series.astype("string").str.len() > 0)
        elif op == "unique":
            passed = ~series.duplicated(keep=False)
        elif op == "email":
            passed = series.astype("string").str.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", na=False)
        elif op == "not_future_date":
            passed = pd.to_datetime(series, errors="coerce") <= pd.Timestamp.today()
        else:
            passed = pd.Series(True, index=df.index)

        failed = df.loc[~passed.fillna(False)].copy()
        failed["failed_rule"] = f"{column} {op} {value}".strip()
        if not failed.empty:
            failed_frames.append(failed)
        results.append(
            {
                "Rule": f"{column} {op} {value}".strip(),
                "Passed rows": int(passed.fillna(False).sum()),
                "Failed rows": int((~passed.fillna(False)).sum()),
                "Compliance %": round(float(passed.fillna(False).mean() * 100), 2),
            }
        )

    return pd.DataFrame(results), pd.concat(failed_frames, ignore_index=True) if failed_frames else pd.DataFrame()


def compare_versions(base: pd.DataFrame, current: pd.DataFrame) -> dict:
    base_cols = set(base.columns)
    current_cols = set(current.columns)
    common = sorted(base_cols & current_cols)
    schema = {
        "Added columns": sorted(current_cols - base_cols),
        "Removed columns": sorted(base_cols - current_cols),
        "Common columns": common,
        "Row change": len(current) - len(base),
        "Column change": len(current.columns) - len(base.columns),
    }
    numeric_summary = []
    for col in common:
        if pd.api.types.is_numeric_dtype(base[col]) and pd.api.types.is_numeric_dtype(current[col]):
            numeric_summary.append(
                {
                    "column": col,
                    "base_mean": base[col].mean(),
                    "current_mean": current[col].mean(),
                    "mean_delta": current[col].mean() - base[col].mean(),
                    "base_missing_pct": base[col].isna().mean() * 100,
                    "current_missing_pct": current[col].isna().mean() * 100,
                }
            )
    return {"schema": schema, "numeric": pd.DataFrame(numeric_summary)}


def drift_detection(base: pd.DataFrame, current: pd.DataFrame) -> pd.DataFrame:
    rows = []
    common = sorted(set(base.columns) & set(current.columns))
    for col in common:
        if pd.api.types.is_numeric_dtype(base[col]) and pd.api.types.is_numeric_dtype(current[col]):
            left = pd.to_numeric(base[col], errors="coerce").dropna()
            right = pd.to_numeric(current[col], errors="coerce").dropna()
            if len(left) >= 5 and len(right) >= 5:
                stat, p_value = stats.ks_2samp(left, right)
                rows.append(
                    {
                        "column": col,
                        "type": "numeric",
                        "drift_score": round(float(stat), 4),
                        "p_value": round(float(p_value), 4),
                        "status": "Drift likely" if p_value < 0.05 else "Stable",
                    }
                )
        else:
            left_dist = base[col].astype("string").value_counts(normalize=True)
            right_dist = current[col].astype("string").value_counts(normalize=True)
            categories = sorted(set(left_dist.index) | set(right_dist.index))
            distance = sum(abs(left_dist.get(cat, 0) - right_dist.get(cat, 0)) for cat in categories) / 2
            rows.append(
                {
                    "column": col,
                    "type": "categorical",
                    "drift_score": round(float(distance), 4),
                    "p_value": np.nan,
                    "status": "Drift likely" if distance > 0.25 else "Stable",
                }
            )
    return pd.DataFrame(rows)


def recommendations(metrics: dict, profile: pd.DataFrame) -> list[str]:
    recs = []
    if metrics["missing_pct"] > 0:
        recs.append(f"Missing data affects {metrics['missing_pct']:.1%} of cells. Impute values only where the business meaning is clear; otherwise preserve a missingness flag.")
    if metrics["duplicate_rows"]:
        recs.append(f"{metrics['duplicate_rows']} duplicate record(s) were detected. Remove exact duplicates before training or reporting.")
    if metrics["outliers"]:
        cols = ", ".join(metrics["outliers"].keys())
        recs.append(f"Outliers appear in {cols}. Investigate whether they are valid extremes, data entry errors, or candidates for capping.")
    if metrics["high_cardinality"]:
        recs.append(f"High-cardinality columns may behave like identifiers: {', '.join(metrics['high_cardinality'])}. Avoid naive one-hot encoding for these.")
    if metrics["imbalance"]:
        recs.append("One or more target-like fields are imbalanced. Use stratified splits and precision/recall style metrics for model evaluation.")
    risky_cols = profile.loc[profile["missing_pct"] >= 30, "column"].tolist()
    if risky_cols:
        recs.append(f"Columns with at least 30% missingness need a keep/drop decision: {', '.join(risky_cols)}.")
    if not recs:
        recs.append("The dataset is in good condition. Continue with validation rules and monitor future versions for drift.")
    return recs


def report_html(df: pd.DataFrame, metrics: dict, issues: list[dict], validation: pd.DataFrame) -> str:
    issue_html = pd.DataFrame(issues).to_html(index=False) if issues else "<p>No major issues detected.</p>"
    validation_html = validation.to_html(index=False) if not validation.empty else "<p>No validation rules were run.</p>"
    preview_html = df.head(20).to_html(index=False)
    return f"""
    <html>
    <head>
      <title>DataOps Studio Quality Report</title>
      <style>
      body {{ font-family: Arial, sans-serif; color: #172033; margin: 32px; }}
      h1, h2 {{ color: #0f766e; }}
      table {{ border-collapse: collapse; width: 100%; margin-bottom: 24px; }}
      th, td {{ border: 1px solid #d0d5dd; padding: 8px; text-align: left; }}
      th {{ background: #f2f4f7; }}
      .score {{ font-size: 42px; font-weight: 800; color: #b45309; }}
      </style>
    </head>
    <body>
      <h1>DataOps Studio Quality Report</h1>
      <p>Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
      <div class="score">{metrics['score']} / 100</div>
      <p>Rows: {metrics['rows']} | Columns: {metrics['columns']} | Missing cells: {metrics['missing_pct']:.2%}</p>
      <h2>Detected Issues</h2>{issue_html}
      <h2>Validation</h2>{validation_html}
      <h2>Dataset Preview</h2>{preview_html}
    </body>
    </html>
    """


def sidebar_dataset() -> tuple[pd.DataFrame, str, dict]:
    st.sidebar.title("DataOps Studio")
    st.sidebar.caption("Intelligent data engineering and quality platform")
    uploaded = st.sidebar.file_uploader("Upload CSV, Excel, or JSON", type=["csv", "xlsx", "xls", "json"])
    use_sample = st.sidebar.toggle("Use sample dataset", value=uploaded is None)
    if uploaded is not None and not use_sample:
        df = read_uploaded_file(uploaded)
        metadata = {"name": uploaded.name, "size_kb": round(uploaded.size / 1024, 2), "source": "upload"}
        return df, uploaded.name, metadata
    df = sample_dataset()
    return df, "Built-in customer quality sample", {"name": "customer_quality_sample", "size_kb": None, "source": "sample"}


df, dataset_name, metadata = sidebar_dataset()

if len(df.columns) == 0:
    st.title("DataOps Studio")
    st.warning("The selected dataset has no columns. Upload a CSV, Excel, or JSON file with a header row and at least one field.")
    st.stop()

metrics, issues, profile = assess_quality(df)

st.title("DataOps Studio")
st.markdown('<span class="status-pill">Interactive Data Quality Workspace</span>', unsafe_allow_html=True)
st.caption("Prepare, validate, transform, monitor, and document structured datasets before analytics or machine learning.")

score_col, rows_col, cols_col, miss_col, dup_col = st.columns(5)
score_col.metric("Quality Score", f"{metrics['score']} / 100")
rows_col.metric("Rows", f"{metrics['rows']:,}")
cols_col.metric("Columns", f"{metrics['columns']:,}")
miss_col.metric("Missing Cells", f"{metrics['missing_pct']:.1%}")
dup_col.metric("Duplicates", f"{metrics['duplicate_rows']:,}")

tabs = st.tabs(
    [
        "Ingestion",
        "Quality",
        "Cleaning",
        "Transformation",
        "Validation",
        "Profiling",
        "Versions & Drift",
        "Assistant",
        "Pipeline & Export",
    ]
)

with tabs[0]:
    st.subheader("Data Ingestion")
    left, right = st.columns([2, 1])
    with left:
        st.dataframe(df.head(100), width="stretch", height=420)
    with right:
        st.write("File metadata")
        st.json(
            {
                "dataset": dataset_name,
                "source": metadata["source"],
                "size_kb": metadata["size_kb"],
                "rows": metrics["rows"],
                "columns": metrics["columns"],
                "memory_mb": round(float(df.memory_usage(deep=True).sum() / 1024 / 1024), 3),
            }
        )
        st.write("Column types")
        st.dataframe(profile[["column", "dtype", "missing_pct", "unique"]], width="stretch", hide_index=True)

with tabs[1]:
    st.subheader("Data Quality Assessment")
    issue_col, penalty_col = st.columns([3, 2])
    with issue_col:
        if issues:
            st.dataframe(pd.DataFrame(issues), width="stretch", hide_index=True)
        else:
            st.success("No major quality issues detected.")
    with penalty_col:
        penalty_df = pd.DataFrame(
            [{"factor": key.replace("_", " ").title(), "penalty": round(value, 2)} for key, value in metrics["penalties"].items()]
        )
        fig = px.bar(penalty_df, x="penalty", y="factor", orientation="h", color="penalty", color_continuous_scale="tealrose")
        fig.update_layout(height=360, margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False)
        st.plotly_chart(fig, width="stretch")
    st.write("Column quality profile")
    st.dataframe(profile, width="stretch", hide_index=True)

with tabs[2]:
    st.subheader("Intelligent Data Cleaning")
    clean_options = {
        "drop_duplicates": st.checkbox("Remove duplicate records", value=True),
        "trim_text": st.checkbox("Trim text values", value=True),
        "parse_dates": st.checkbox("Parse date-like fields", value=True),
        "impute_missing": st.checkbox("Impute missing values", value=True),
        "standardize_categories": st.checkbox("Standardize category labels", value=True),
        "cap_outliers": st.checkbox("Cap numeric outliers with IQR bounds", value=False),
    }
    cleaned_df, cleaning_log = automated_cleaning(df, clean_options)
    st.write("Cleaning log")
    st.dataframe(pd.DataFrame({"step": cleaning_log}), width="stretch", hide_index=True)
    st.write("Cleaned preview")
    st.dataframe(cleaned_df.head(100), width="stretch", height=360)
    st.download_button("Download cleaned CSV", cleaned_df.to_csv(index=False).encode("utf-8"), "cleaned_dataset.csv", "text/csv")

with tabs[3]:
    st.subheader("Data Transformation")
    num_cols = numeric_columns(df)
    cat_cols = [col for col in categorical_columns(df) if df[col].nunique(dropna=True) <= 20]
    date_cols = possible_date_columns(df)
    transform_options = {
        "numeric_columns": st.multiselect("Numeric columns", num_cols, default=num_cols[:3]),
        "standardize": st.checkbox("Create z-score features", value=True),
        "normalize": st.checkbox("Create min-max features", value=False),
        "date_columns": st.multiselect("Date feature extraction", date_cols, default=date_cols[:1]),
        "encode_columns": st.multiselect("One-hot encode categorical columns", cat_cols, default=[]),
    }
    transformed_df, transform_log = transform_data(df, transform_options)
    st.dataframe(pd.DataFrame({"step": transform_log}), width="stretch", hide_index=True)
    st.dataframe(transformed_df.head(100), width="stretch", height=360)
    st.download_button("Download transformed CSV", transformed_df.to_csv(index=False).encode("utf-8"), "analysis_ready_dataset.csv", "text/csv")

with tabs[4]:
    st.subheader("Data Validation Engine")
    st.caption("Create business rules and inspect failed records.")
    default_rules = []
    if "age" in df.columns:
        default_rules.append({"column": "age", "operator": ">=", "value": "0"})
    if "salary" in df.columns:
        default_rules.append({"column": "salary", "operator": ">", "value": "0"})
    if "email" in df.columns:
        default_rules.append({"column": "email", "operator": "email", "value": ""})
    rule_count = st.number_input("Number of rules", min_value=1, max_value=8, value=max(1, len(default_rules)))
    rules = []
    operators = [">", ">=", "<", "<=", "==", "!=", "required", "unique", "email", "not_future_date"]
    for idx in range(int(rule_count)):
        defaults = default_rules[idx] if idx < len(default_rules) else {"column": df.columns[0], "operator": "required", "value": ""}
        c1, c2, c3 = st.columns([2, 1.5, 2])
        column = c1.selectbox(f"Column {idx + 1}", df.columns.tolist(), index=df.columns.tolist().index(defaults["column"]) if defaults["column"] in df.columns else 0)
        operator = c2.selectbox(f"Operator {idx + 1}", operators, index=operators.index(defaults["operator"]))
        value = c3.text_input(f"Value {idx + 1}", value=defaults["value"])
        rules.append({"column": column, "operator": operator, "value": value})
    validation_report, failed_records = validate_rules(df, rules)
    st.write("Rule compliance")
    st.dataframe(validation_report, width="stretch", hide_index=True)
    st.write("Failed records")
    if failed_records.empty:
        st.success("All records passed the configured validation rules.")
    else:
        st.dataframe(failed_records, width="stretch", height=320)

with tabs[5]:
    st.subheader("Data Profiling")
    col_a, col_b = st.columns(2)
    with col_a:
        st.write("Missing values by column")
        missing_fig = px.bar(profile, x="column", y="missing_pct", color="missing_pct", color_continuous_scale="oranges")
        missing_fig.update_layout(height=340, xaxis_title="", yaxis_title="Missing %", coloraxis_showscale=False)
        st.plotly_chart(missing_fig, width="stretch")
    with col_b:
        selected = st.selectbox("Inspect distribution", df.columns.tolist())
        if pd.api.types.is_numeric_dtype(df[selected]):
            fig = px.histogram(df, x=selected, marginal="box", nbins=30, color_discrete_sequence=[PRIMARY])
        else:
            counts = df[selected].astype("string").value_counts().head(20).reset_index()
            counts.columns = [selected, "count"]
            fig = px.bar(counts, x=selected, y="count", color="count", color_continuous_scale="teal")
        fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False)
        st.plotly_chart(fig, width="stretch")
    if len(numeric_columns(df)) >= 2:
        st.write("Correlation heatmap")
        corr = df[numeric_columns(df)].corr(numeric_only=True)
        heat = go.Figure(data=go.Heatmap(z=corr.values, x=corr.columns, y=corr.index, colorscale="RdBu", zmin=-1, zmax=1))
        heat.update_layout(height=460, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(heat, width="stretch")
    st.write("Descriptive statistics")
    st.dataframe(df.describe(include="all").transpose(), width="stretch")

with tabs[6]:
    st.subheader("Dataset Version Control & Drift Detection")
    comparison_file = st.file_uploader("Upload a current or comparison dataset", type=["csv", "xlsx", "xls", "json"], key="comparison_file")
    if comparison_file is None:
        current_df = df.copy()
        for col in numeric_columns(current_df):
            current_df[col] = current_df[col] * np.random.default_rng(7).normal(1.03, 0.04, size=len(current_df))
        st.info("Upload a second dataset to compare real versions. A lightly shifted copy is shown for demonstration.")
    else:
        current_df = read_uploaded_file(comparison_file)
    comparison = compare_versions(df, current_df)
    schema_col, drift_col = st.columns([1, 2])
    with schema_col:
        st.write("Schema comparison")
        st.json(comparison["schema"])
    with drift_col:
        drift = drift_detection(df, current_df)
        st.write("Drift summary")
        st.dataframe(drift, width="stretch", hide_index=True)
        if not drift.empty:
            drift_fig = px.bar(drift, x="column", y="drift_score", color="status", color_discrete_map={"Stable": PRIMARY, "Drift likely": ACCENT})
            drift_fig.update_layout(height=320, yaxis_title="Drift score")
            st.plotly_chart(drift_fig, width="stretch")
    if not comparison["numeric"].empty:
        st.write("Numeric version deltas")
        st.dataframe(comparison["numeric"], width="stretch", hide_index=True)

with tabs[7]:
    st.subheader("AI Data Quality Assistant")
    st.caption("Rule-based recommendations generated from the quality profile.")
    for rec in recommendations(metrics, profile):
        st.markdown(f'<div class="recommendation">{rec}</div>', unsafe_allow_html=True)
    st.write("Priority action list")
    priority = pd.DataFrame(issues).head(8) if issues else pd.DataFrame({"Issue": ["Ready for analysis"], "Recommended action": ["Run validation and monitor future versions."]})
    st.dataframe(priority, width="stretch", hide_index=True)

with tabs[8]:
    st.subheader("Pipeline Builder & Export")
    st.caption("Configure a reusable preprocessing workflow and export datasets or reports.")
    p1, p2, p3, p4 = st.columns(4)
    step_clean = p1.checkbox("Cleaning", value=True)
    step_validate = p2.checkbox("Validation", value=True)
    step_transform = p3.checkbox("Transformation", value=False)
    step_export = p4.checkbox("Export", value=True)

    pipeline_log = []
    pipeline_df = df.copy()
    if step_clean:
        pipeline_df, log = automated_cleaning(
            pipeline_df,
            {
                "drop_duplicates": True,
                "trim_text": True,
                "parse_dates": True,
                "impute_missing": True,
                "standardize_categories": True,
                "cap_outliers": False,
            },
        )
        pipeline_log.extend(log)
    if step_transform:
        pipeline_df, log = transform_data(
            pipeline_df,
            {
                "numeric_columns": numeric_columns(pipeline_df),
                "standardize": True,
                "normalize": False,
                "date_columns": possible_date_columns(pipeline_df),
                "encode_columns": [],
            },
        )
        pipeline_log.extend(log)
    validation_report_for_export, _ = validate_rules(df, rules if "rules" in locals() else [])
    if step_validate:
        pipeline_log.append(f"Ran {len(validation_report_for_export)} validation rule(s).")
    if step_export:
        pipeline_log.append("Prepared export artifacts.")

    config = {
        "dataset": dataset_name,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "steps": {
            "cleaning": step_clean,
            "validation": step_validate,
            "transformation": step_transform,
            "export": step_export,
        },
    }
    st.write("Pipeline execution log")
    st.dataframe(pd.DataFrame({"step": pipeline_log or ["No pipeline steps selected."]}), width="stretch", hide_index=True)
    st.download_button("Download pipeline config JSON", json.dumps(config, indent=2).encode("utf-8"), "dataops_pipeline.json", "application/json")
    st.download_button("Download pipeline output CSV", pipeline_df.to_csv(index=False).encode("utf-8"), "pipeline_output.csv", "text/csv")
    html_report = report_html(df, metrics, issues, validation_report_for_export)
    st.download_button("Download quality report HTML", html_report.encode("utf-8"), "data_quality_report.html", "text/html")

