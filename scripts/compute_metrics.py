from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def compute_metrics(risk_free_rate: float = 0.06) -> pd.DataFrame:
    nav = pd.read_csv(PROCESSED_DIR / "nav_daily.csv", parse_dates=["date"])
    benchmark = pd.read_csv(PROCESSED_DIR / "benchmark_daily.csv", parse_dates=["date"])
    bench_ret = benchmark.sort_values("date")["benchmark_value"].pct_change().dropna().reset_index(drop=True)
    rows = []
    for code, group in nav.sort_values(["scheme_code", "date"]).groupby("scheme_code"):
        returns = group["nav"].pct_change().dropna()
        years = len(returns) / 252
        cagr = (group["nav"].iloc[-1] / group["nav"].iloc[0]) ** (1 / years) - 1
        vol = returns.std() * math.sqrt(252)
        sharpe = ((returns.mean() * 252) - risk_free_rate) / vol
        aligned = pd.concat([returns.reset_index(drop=True), bench_ret], axis=1).dropna()
        beta = aligned.iloc[:, 0].cov(aligned.iloc[:, 1]) / aligned.iloc[:, 1].var()
        var_95 = np.percentile(returns, 5)
        max_drawdown = (group["nav"] / group["nav"].cummax() - 1).min()
        rows.append([code, cagr, vol, sharpe, beta, var_95, max_drawdown, returns.mean() * 252])
    out = pd.DataFrame(rows, columns=["scheme_code", "cagr", "annual_volatility", "sharpe_ratio", "beta", "var_95_daily", "max_drawdown", "annual_return"])
    out.to_csv(PROCESSED_DIR / "performance_metrics.csv", index=False)
    return out


if __name__ == "__main__":
    print(compute_metrics().round(4))
