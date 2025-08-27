from __future__ import annotations
import pandas as pd
import numpy as np
from typing import Dict, Tuple

NUMERIC_DTYPES = ["int16", "int32", "int64", "float16", "float32", "float64"]

def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Make column names snake_case, trimmed, and unique."""
    df = df.copy()
    cols = (
        df.columns
        .str.strip()
        .str.replace("\n", " ", regex=False)
        .str.replace(r"[^0-9a-zA-Z]+", "_", regex=True)
        .str.strip("_")
        .str.lower()
    )
    # Ensure uniqueness
    seen = {}
    new_cols = []
    for c in cols:
        count = seen.get(c, 0)
        if count:
            new_cols.append(f"{c}_{count}")
        else:
            new_cols.append(c)
        seen[c] = count + 1
    df.columns = new_cols
    return df

def infer_column_types(df: pd.DataFrame) -> Dict[str, str]:
    """Infer column types: numeric, categorical, datetime, text."""
    types: Dict[str, str] = {}
    for col in df.columns:
        s = df[col]
        if pd.api.types.is_numeric_dtype(s):
            types[col] = "numeric"
        elif pd.api.types.is_datetime64_any_dtype(s):
            types[col] = "datetime"
        else:
            # try parse datetime
            try:
                parsed = pd.to_datetime(s, errors="raise", infer_datetime_format=True)
                df[col] = parsed
                types[col] = "datetime"
            except Exception:
                # categorical vs text heuristic
                uniq = s.dropna().unique()
                cardinality = len(uniq)
                if 1 < cardinality <= max(20, int(0.05 * len(s))):
                    types[col] = "categorical"
                else:
                    types[col] = "text"
    return types

def summarize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Return per-column summary: non_null, missing_pct, unique, dtype."""
    non_null = df.notnull().sum()
    missing_pct = df.isnull().mean() * 100
    unique_vals = df.nunique(dropna=True)
    dtype = df.dtypes.astype(str)
    summary = pd.DataFrame({
        "non_null": non_null,
        "missing_pct": missing_pct.round(2),
        "unique": unique_vals,
        "dtype": dtype,
    })
    return summary

def apply_basic_cleaning(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning: strip strings, drop fully empty columns."""
    df = df.copy()
    for col in df.columns:
        if pd.api.types.is_object_dtype(df[col]):
            df[col] = df[col].astype(str).str.strip()
    df = df.dropna(axis=1, how="all")
    return df

def build_filters(df: pd.DataFrame, types: Dict[str, str]) -> Tuple[dict, dict]:
    """Return dicts of numeric ranges and categorical unique options."""
    numeric_filters = {}
    categorical_filters = {}
    for col, t in types.items():
        if t == "numeric":
            s = df[col].astype(float)
            numeric_filters[col] = (float(np.nanmin(s)), float(np.nanmax(s)))
        elif t == "categorical":
            categorical_filters[col] = sorted(df[col].dropna().unique().tolist())
    return numeric_filters, categorical_filters
