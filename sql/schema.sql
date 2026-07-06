PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS funds (
  scheme_code INTEGER PRIMARY KEY,
  fund_name TEXT NOT NULL,
  asset_class TEXT NOT NULL,
  category TEXT NOT NULL,
  plan TEXT NOT NULL,
  scheme_aum_cr REAL NOT NULL,
  risk_label TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS nav_daily (
  date TEXT NOT NULL,
  scheme_code INTEGER NOT NULL,
  nav REAL NOT NULL,
  PRIMARY KEY (date, scheme_code),
  FOREIGN KEY (scheme_code) REFERENCES funds(scheme_code)
);
CREATE TABLE IF NOT EXISTS benchmark_daily (
  date TEXT PRIMARY KEY,
  benchmark_name TEXT NOT NULL,
  benchmark_value REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS performance_metrics (
  scheme_code INTEGER PRIMARY KEY,
  cagr REAL,
  annual_volatility REAL,
  sharpe_ratio REAL,
  beta REAL,
  var_95_daily REAL,
  max_drawdown REAL,
  annual_return REAL,
  recommendation_score REAL,
  FOREIGN KEY (scheme_code) REFERENCES funds(scheme_code)
);
CREATE TABLE IF NOT EXISTS cohort_returns (
  scheme_code INTEGER,
  year INTEGER,
  start_nav REAL,
  end_nav REAL,
  calendar_return REAL,
  PRIMARY KEY (scheme_code, year)
);
