from __future__ import annotations
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import Optional, List

def histogram(df: pd.DataFrame, x: str, color: Optional[str] = None):
    return px.histogram(df, x=x, color=color, marginal="box", nbins=30)

def boxplot(df: pd.DataFrame, y: str, x: Optional[str] = None, color: Optional[str] = None):
    return px.box(df, y=y, x=x, color=color, points="suspectedoutliers")

def scatter(df: pd.DataFrame, x: str, y: str, color: Optional[str] = None):
    return px.scatter(df, x=x, y=y, color=color, trendline="ols")

def line(df: pd.DataFrame, x: str, y: str, color: Optional[str] = None):
    return px.line(df, x=x, y=y, color=color)

def bar(df: pd.DataFrame, x: str, y: str, color: Optional[str] = None):
    return px.bar(df, x=x, y=y, color=color, barmode="group")

def corr_heatmap(df: pd.DataFrame, numeric_cols: List[str]):
    corr = df[numeric_cols].corr()
    fig = go.Figure(data=go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.index,
        coloraxis="coloraxis"
    ))
    fig.update_layout(coloraxis={'colorscale': 'RdBu'}, coloraxis_showscale=True)
    return fig
