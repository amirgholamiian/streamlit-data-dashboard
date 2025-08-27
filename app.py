from __future__ import annotations
import io
from pathlib import Path
import pandas as pd
import streamlit as st
from src.data_loader import load_csv
from src.utils import infer_column_types, summarize_dataframe, build_filters
from src import plots

st.set_page_config(page_title="Data Analysis Dashboard", layout="wide")
st.title("📊 Data Analysis Dashboard")
st.caption("Upload a CSV, explore and visualize interactively.")

# -- Sidebar: data input
st.sidebar.header("1) Data Source")
uploaded = st.sidebar.file_uploader("Upload CSV", type=["csv"]) 
use_sample = st.sidebar.checkbox("Use sample dataset (data/sample.csv)")

if uploaded:
    df = pd.read_csv(uploaded)
elif use_sample:
    sample_path = Path("data/sample.csv")
    if sample_path.exists():
        df = load_csv(sample_path)
    else:
        st.sidebar.error("Sample file not found at data/sample.csv")
        st.stop()
else:
    st.info("👈 Upload a CSV file or select 'Use sample dataset' from the sidebar.")
    st.stop()

# Clean + infer
df.columns = df.columns.astype(str)
df = df.copy()
summary_placeholder = st.empty()

# Try to parse likely datetime columns
for col in df.columns:
    if df[col].dtype == object:
        try:
            parsed = pd.to_datetime(df[col], errors="raise", infer_datetime_format=True)
            # Only convert if at least 70% successful
            valid_ratio = parsed.notna().mean()
            if valid_ratio > 0.7:
                df[col] = parsed
        except Exception:
            pass

col_types = infer_column_types(df)

with st.expander("🔎 Column type inference", expanded=False):
    st.json(col_types)

summary = summarize_dataframe(df)
summary_placeholder.dataframe(summary, use_container_width=True)

# -- Sidebar: filters
st.sidebar.header("2) Filters")
num_filters, cat_filters = build_filters(df, col_types)
filtered = df.copy()

for col, (min_v, max_v) in num_filters.items():
    lo, hi = st.sidebar.slider(f"{col} range", float(min_v), float(max_v), (float(min_v), float(max_v)))
    filtered = filtered[(filtered[col] >= lo) & (filtered[col] <= hi)]

for col, options in cat_filters.items():
    selected = st.sidebar.multiselect(f"{col} filter", options)
    if selected:
        filtered = filtered[filtered[col].isin(selected)]

st.subheader("Filtered data preview")
st.dataframe(filtered.head(200), use_container_width=True)

# -- Analytics & Visuals
st.sidebar.header("3) Visualizations")
chart_type = st.sidebar.selectbox("Chart type", ["histogram", "box", "scatter", "line", "bar", "corr_heatmap"]) 

st.subheader("Charts")

if chart_type == "corr_heatmap":
    numeric_cols = [c for c, t in col_types.items() if t == "numeric"]
    if len(numeric_cols) >= 2:
        fig = plots.corr_heatmap(filtered, numeric_cols)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need at least two numeric columns for a correlation heatmap.")
else:
    cols = filtered.columns.tolist()
    x = st.selectbox("X axis", cols)
    y = None
    color = st.selectbox("Color (optional)", [None] + cols)

    if chart_type in {"scatter", "line", "bar", "box"}:
        y = st.selectbox("Y axis", [c for c in cols if c != x])

    if chart_type == "histogram":
        fig = plots.histogram(filtered, x=x, color=color)
    elif chart_type == "box":
        fig = plots.boxplot(filtered, y=y, x=None, color=color)
    elif chart_type == "scatter":
        fig = plots.scatter(filtered, x=x, y=y, color=color)
    elif chart_type == "line":
        fig = plots.line(filtered, x=x, y=y, color=color)
    elif chart_type == "bar":
        fig = plots.bar(filtered, x=x, y=y, color=color)
    else:
        fig = None

    if fig is not None:
        st.plotly_chart(fig, use_container_width=True)

# -- Aggregations
st.subheader("Quick Aggregations")
with st.form("agg_form"):
    agg_col = st.selectbox("Group by column", filtered.columns)
    value_col = st.selectbox("Value column", [c for c, t in col_types.items() if t == "numeric"]) 
    agg_func = st.selectbox("Aggregation", ["mean", "sum", "min", "max", "count"])
    submitted = st.form_submit_button("Run aggregation")

if submitted:
    grouped = filtered.groupby(agg_col, dropna=False)[value_col].agg(agg_func).reset_index(name=f"{value_col}_{agg_func}")
    st.dataframe(grouped, use_container_width=True)
    buf = io.StringIO()
    grouped.to_csv(buf, index=False)
    st.download_button("Download aggregation CSV", data=buf.getvalue(), file_name="aggregation.csv", mime="text/csv")

# -- Export filtered data
st.subheader("Export")
export_buf = io.StringIO()
filtered.to_csv(export_buf, index=False)
st.download_button("Download filtered CSV", data=export_buf.getvalue(), file_name="filtered_data.csv", mime="text/csv")
