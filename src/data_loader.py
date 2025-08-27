from __future__ import annotations
import pandas as pd
from pathlib import Path
from .utils import clean_column_names, apply_basic_cleaning

def load_csv(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = clean_column_names(df)
    df = apply_basic_cleaning(df)
    return df
