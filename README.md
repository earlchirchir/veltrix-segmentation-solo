# Veltrix Customer & Buyer Segmentation

Solo data-science project by Earl Chirchir (Amdari internship).

## Overview
Veltrix is a synthetic UK estate agency and new-homes developer dataset covering roughly 102,000 customer records from 1 January 2023 to 30 September 2026 (about 19.1M total rows across 13 tables). The goal of this project is to:

1. Audit and clean the raw multi-table dataset and build a customer-level feature table without target leakage.
2. Segment customers into actionable groups (targeting 6–9 segments) using clustering models tracked in MLflow.
3. Validate the segments internally (silhouette, cluster balance, bootstrap stability) and externally against business outcomes (conversion rate, revenue, late-payment rate).
4. Name data-driven personas and define P1–P3 sales routing tiers.
5. Deploy the winning model as an interactive Streamlit app and present the findings in a concise non-technical slide deck.

> **Note on data:** All records are synthetic and do not represent real people. Raw data, extracted CSVs, and Parquet files are excluded from Git via `.gitignore`.

## Folder Layout
```text
veltrix-segmentation-solo/
├── app/                # Streamlit app and saved model artefacts (Step 5)
├── data/               # Local only (ignored by Git): raw Parquet & extracted CSVs
├── deliverables/       # Presentation deck and speaker notes (Step 6)
├── docs/               # Data quality report, decision log, hand-off summary
├── features/           # Engineered feature tables, outcomes, dictionary (local Parquet ignored)
├── mlruns/             # Local MLflow tracking store (ignored by Git)
├── notebooks/          # Step-by-step Jupyter notebooks (01 to 04)
├── reports/            # Validation report, personas table, and saved PNG figures
├── convert_to_csv.py   # Step 1: DuckDB Parquet-to-CSV exporter
├── requirements.txt    # Project Python dependencies
└── README.md           # This file
```

## Setup & How to Run (Windows PowerShell)
1. Create and activate the virtual environment (Python 3.11):
   ```powershell
   & "$env:APPDATA\uv\python\cpython-3.11.15-windows-x86_64-none\python.exe" -m venv .venv
   .\.venv\Scripts\python.exe -m pip install --upgrade pip
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. Run JupyterLab using the project environment:
   ```powershell
   .\.venv\Scripts\python.exe -m jupyter lab
   ```
3. View MLflow experiments locally (after Step 3):
   ```powershell
   .\.venv\Scripts\python.exe -m mlflow ui
   ```
4. Run the Streamlit app locally (after Step 5):
   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
   ```
