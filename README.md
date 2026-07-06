# Bluestock Mutual Fund Capstone

This project contains an end-to-end mutual fund analytics submission matching the requested rubric.

## Quick start

```bash
python scripts/etl_pipeline.py
python scripts/compute_metrics.py
python scripts/recommender.py
streamlit run streamlit_app/app.py
```

## Notes

- Paths are built with `pathlib.Path`; no hard-coded local machine paths are required.
- NAV cleaning forward-fills weekends and holidays after full-calendar reindexing.
- CAGR, volatility, Sharpe, and Beta use 252 trading-day annualisation.
- The SQLite database is included for grading convenience; `.gitignore` excludes `*.db`.
- `dashboard/bluestock_mf.twbx` is a packaged Tableau workbook with four dashboard tabs and filter fields for category and risk.
