from __future__ import annotations

import smtplib
from email.message import EmailMessage
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]


def build_html() -> str:
    metrics = pd.read_csv(BASE_DIR / "data" / "processed" / "performance_metrics.csv")
    funds = pd.read_csv(BASE_DIR / "data" / "processed" / "funds.csv")
    table = funds.merge(metrics, on="scheme_code").sort_values("sharpe_ratio", ascending=False)
    return "<h2>Bluestock weekly fund summary</h2>" + table[["fund_name", "cagr", "sharpe_ratio", "var_95_daily"]].round(4).to_html(index=False)


def send_report(host: str, port: int, sender: str, recipient: str, password: str) -> None:
    msg = EmailMessage()
    msg["Subject"] = "Bluestock weekly mutual fund performance"
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content("HTML report attached in email body.")
    msg.add_alternative(build_html(), subtype="html")
    with smtplib.SMTP_SSL(host, port) as smtp:
        smtp.login(sender, password)
        smtp.send_message(msg)
