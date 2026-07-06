from __future__ import annotations

from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def recommend(risk_profile: str = "moderate", top_n: int = 3) -> pd.DataFrame:
    funds = pd.read_csv(PROCESSED_DIR / "funds.csv")
    metrics = pd.read_csv(PROCESSED_DIR / "performance_metrics.csv")
    df = funds.merge(metrics, on="scheme_code")
    risk_penalty = {"conservative": 45, "moderate": 25, "aggressive": 8}.get(risk_profile, 25)
    df["score"] = (
        df["sharpe_ratio"] * 35
        + df["cagr"] * 100
        - df["annual_volatility"] * risk_penalty
        - df["max_drawdown"].abs() * 20
    )
    return df.sort_values("score", ascending=False).head(top_n)


if __name__ == "__main__":
    print(recommend()[["fund_name", "category", "score", "sharpe_ratio", "cagr"]].to_string(index=False))
