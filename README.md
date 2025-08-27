# 📊 Streamlit Data Analysis Dashboard
A production‑quality, portfolio‑ready dashboard built with Python, Streamlit, pandas, and Plotly.

## Features
- Upload a CSV or use the included sample
- Automatic type inference (numeric/categorical/datetime/text)
- Interactive filters and instant visualizations (histogram, scatter, line, box, bar)
- Correlation heatmap for numeric columns
- Quick groupby aggregations with CSV export
- Modular codebase with tests and lint config

## Getting Started
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Project Layout
```
streamlit-data-dashboard/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── setup.cfg
├── data/
│   └── sample.csv
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── plots.py
│   └── utils.py
└── tests/
    └── test_utils.py
```

## Demo Walkthrough
1. Launch the app and upload your CSV (or tick "Use sample dataset").
2. Inspect inferred column types and the summary table.
3. Use sidebar filters to subset your data.
4. Build charts and explore correlations.
5. Run a quick aggregation and download the result.
6. Export the filtered dataset as CSV.

## Notes
- Designed for datasets up to a few hundred thousand rows (depending on your machine).
- For larger data or multi-user deployments, consider adding a database + caching layer.

## License
MIT
