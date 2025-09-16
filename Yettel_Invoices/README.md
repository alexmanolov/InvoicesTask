# Yettel – Task 1: ETL Pipeline (Python + SQLite)

This directory contains my solution for **Task 1 – ETL Pipeline**, as described in the parent repository.

## Overview

The pipeline follows a **medallion architecture** (Bronze → Silver → Gold):

- **Bronze (landing_zone/)**  
  Raw JSON is downloaded from the provided GitHub URL and stored as-is.

- **Silver (data/silver/)**  
  Data is normalized and cleaned into tabular format using pandas, then saved as Parquet files:
  - `invoices.parquet`
  - `addons.parquet`
  - `roaming.parquet`

- **Gold (data/gold/)**  
  Data is loaded into a **SQLite database** simulating BigQuery, with a star schema design:
  - **Dimensions:** `dim_customer`, `dim_plan`, `dim_addon`, `dim_roaming`
  - **Fact:** `fact_invoice`
  - **Bridge tables:** `bridge_invoice_addon`, `bridge_invoice_roaming`

---

## Project structure

```
Yettel_Invoices/
├─ pipeline.py              # Orchestrates the ETL process
├─ requirements.txt         # Python dependencies
├─ .env.example             # Example configuration
├─ etl/                     # ETL library code
│  ├─ config.py             # Config & constants
│  ├─ extract.py            # Download JSON (Bronze)
│  ├─ transform.py          # Normalize & save Parquet (Silver)
│  ├─ load.py               # Load into SQLite (Gold)
│  └─ utils.py              # Logging & helpers
├─ landing_zone/            # Raw data (Bronze) – empty in repo (.gitkeep)
├─ data/
│  ├─ silver/               # Normalized data (Parquet) – empty in repo (.gitkeep)
│  └─ gold/                 # SQLite DB – empty in repo (.gitkeep)
└─ logs/                    # Log files – empty in repo (.gitkeep)
```

---

## How to run

1. **Create and activate virtual environment**

```bash
python -m venv .venv
# Linux/Mac
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Windows (Git Bash)
source .venv/Scripts/activate
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Run the pipeline**

```bash
python pipeline.py
```

---

## Expected outputs

After running the pipeline:

- `landing_zone/raw_telecom_data.json` (Bronze – raw input)  
- `data/silver/*.parquet` (Silver – cleaned data)  
- `data/gold/warehouse.db` (Gold – SQLite database with star schema)  

---

## Verification queries (SQLite – Gold layer)

- Total sums from fact_invoice  
  ![Totals](reports/summary_totals.png)

- Top 10 customers by revenue  
  ![Top Customers](reports/top_customers.png)

- Add-on usage distribution  
  ![Addons](reports/top_addons.png)

- Roaming package usage  
  ![Roaming](reports/top_roaming.png)

---

## Notes
- `.gitignore` excludes generated data, logs, and the virtual environment.  
- Empty folders are tracked via `.gitkeep` so the structure is preserved in GitHub.  
- The pipeline is idempotent – re-running it will refresh Silver and Gold without duplicates.
