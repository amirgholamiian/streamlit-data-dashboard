from __future__ import annotations
import pandas as pd
from src.utils import clean_column_names, infer_column_types, summarize_dataframe

def test_clean_column_names_uniqueness():
    df = pd.DataFrame({"A ": [1], "A": [2], "B-C": [3]})
    out = clean_column_names(df)
    assert list(out.columns) == ["a", "a_1", "b_c"]

def test_infer_column_types_basic():
    df = pd.DataFrame({
        "num": [1, 2, 3],
        "cat": ["x", "y", "x"],
        "dt": pd.date_range("2024-01-01", periods=3),
        "text": ["lorem", "ipsum", "dolor"]
    })
    types = infer_column_types(df)
    assert types["num"] == "numeric"
    assert types["cat"] in {"categorical", "text"}
    assert types["dt"] == "datetime"

def test_summarize_dataframe_columns():
    df = pd.DataFrame({"a": [1, None, 3], "b": ["x", "y", None]})
    summary = summarize_dataframe(df)
    assert set(["non_null", "missing_pct", "unique", "dtype"]).issubset(summary.columns)
