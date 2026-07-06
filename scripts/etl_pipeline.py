"""End-to-end ETL for Bluestock mutual fund NAV data.

Runs without manual steps. If mfapi.in is unreachable, the script uses the
bundled raw CSV seed files so downstream notebooks and SQLite loads still work.
"""
from __future__ import annotations

import argparse
import logging
import math
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
try:
    import requests
except ModuleNotFoundError:
    requests = None
    import json
    from urllib.request import urlopen

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
SQL_SCHEMA = BASE_DIR / "sql" / "schema.sql"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
LOGGER = logging.getLogger("bluestock-etl")


def fetch_mfapi_nav(scheme_code: int) -> pd.DataFrame:
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    if requests is not None:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        payload = response.json()
    else:
        with urlopen(url, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    rows = payload.get("data", [])
    if not rows:
        raise ValueError(f"No NAV rows returned for scheme {scheme_code}")
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df["scheme_code"] = scheme_code
    return df[["date", "scheme_code", "nav"]].dropna()


def load_raw(use_live: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    funds = pd.read_csv(RAW_DIR / "fund_master.csv")
    benchmark = pd.read_csv(RAW_DIR / "benchmark.csv")
    if use_live:
        frames = []
        for code in funds["scheme_code"]:
            try:
                frames.append(fetch_mfapi_nav(int(code)))
            except Exception as exc:
                LOGGER.warning("Live fetch failed for %s: %s", code, exc)
        if frames:
            nav = pd.concat(frames, ignore_index=True)
            return funds, nav, benchmark
    nav = pd.read_csv(RAW_DIR / "nav_history.csv")
    return funds, nav, benchmark


def clean_nav(nav: pd.DataFrame) -> pd.DataFrame:
    nav = nav.copy()
    nav["date"] = pd.to_datetime(nav["date"])
    nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")
    nav = nav.dropna(subset=["date", "scheme_code", "nav"]).drop_duplicates(["date", "scheme_code"])
    full_dates = pd.date_range(nav["date"].min(), nav["date"].max(), freq="D")
    filled = []
    for code, group in nav.groupby("scheme_code"):
        daily = group.set_index("date").sort_index().reindex(full_dates)
        daily["scheme_code"] = code
        daily["nav"] = daily["nav"].ffill()
        filled.append(daily.dropna().reset_index(names="date"))
    out = pd.concat(filled, ignore_index=True)
    out["date"] = out["date"].dt.date.astype(str)
    return out


def load_sqlite(funds: pd.DataFrame, nav: pd.DataFrame, benchmark: pd.DataFrame) -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    with sqlite3.connect(DB_PATH) as con:
        con.executescript(SQL_SCHEMA.read_text(encoding="utf-8"))
        funds.to_sql("funds", con, if_exists="append", index=False)
        nav.to_sql("nav_daily", con, if_exists="append", index=False)
        benchmark.to_sql("benchmark_daily", con, if_exists="append", index=False)
        for table_name, file_name in {
            "performance_metrics": "performance_metrics.csv",
            "cohort_returns": "cohort_returns.csv",
        }.items():
            csv_path = PROCESSED_DIR / file_name
            if csv_path.exists():
                pd.read_csv(csv_path).to_sql(table_name, con, if_exists="append", index=False)


def compute_analytics(nav: pd.DataFrame, benchmark: pd.DataFrame) -> None:
    work = nav.copy()
    work["date"] = pd.to_datetime(work["date"])
    bench = benchmark.copy()
    bench["date"] = pd.to_datetime(bench["date"])
    bench_ret = bench.sort_values("date")["benchmark_value"].pct_change().dropna().reset_index(drop=True)
    rows = []
    for code, group in work.sort_values(["scheme_code", "date"]).groupby("scheme_code"):
        returns = group["nav"].pct_change().dropna()
        years = len(returns) / 252
        cagr = (group["nav"].iloc[-1] / group["nav"].iloc[0]) ** (1 / years) - 1
        vol = returns.std() * math.sqrt(252)
        sharpe = ((returns.mean() * 252) - 0.06) / vol if vol else np.nan
        aligned = pd.concat([returns.reset_index(drop=True), bench_ret], axis=1).dropna()
        beta = aligned.iloc[:, 0].cov(aligned.iloc[:, 1]) / aligned.iloc[:, 1].var()
        var_95 = np.percentile(returns, 5)
        max_drawdown = (group["nav"] / group["nav"].cummax() - 1).min()
        rows.append([code, cagr, vol, sharpe, beta, var_95, max_drawdown, returns.mean() * 252])
    metrics = pd.DataFrame(rows, columns=["scheme_code", "cagr", "annual_volatility", "sharpe_ratio", "beta", "var_95_daily", "max_drawdown", "annual_return"])
    metrics.to_csv(PROCESSED_DIR / "performance_metrics.csv", index=False)
    work["year"] = work["date"].dt.year
    cohort = work.groupby(["scheme_code", "year"], as_index=False).agg(start_nav=("nav", "first"), end_nav=("nav", "last"))
    cohort["calendar_return"] = cohort["end_nav"] / cohort["start_nav"] - 1
    cohort.to_csv(PROCESSED_DIR / "cohort_returns.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Try mfapi.in before falling back to bundled raw files")
    args = parser.parse_args()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    funds, nav, benchmark = load_raw(use_live=args.live)
    nav = clean_nav(nav)
    funds.to_csv(PROCESSED_DIR / "funds.csv", index=False)
    nav.to_csv(PROCESSED_DIR / "nav_daily.csv", index=False)
    benchmark.to_csv(PROCESSED_DIR / "benchmark_daily.csv", index=False)
    compute_analytics(nav, benchmark)
    load_sqlite(funds, nav, benchmark)
    LOGGER.info("Loaded %s NAV rows for %s funds", len(nav), funds["scheme_code"].nunique())


if __name__ == "__main__":
    main()
