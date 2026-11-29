# Runbook

## Ingest
`python -m exchangepulse.cli ingest`

## Validate
`python -m exchangepulse.cli validate --output data/reports/data_quality_report.csv`

## Unit tests
`pytest -v --cov=exchangepulse`

## Expected local files
- `data/raw/batches/<batch_id>/*_daily.csv`
- `data/raw/batches/<batch_id>/manifest.json`
- `data/raw/*_daily.csv` (latest successful batch)
- `data/reports/data_quality_report.csv`

## Troubleshooting
- Empty provider response: retry later and check symbol/provider availability.
- Missing `Adj Close`: provider schema may have changed; do not silently substitute Close.
- Azure authentication: run `az login`, confirm tenant/subscription, and verify RBAC scope.
- Azure SQL connection: confirm ODBC Driver 18, firewall access, server/database values and credentials.
- dbt connection: run `dbt debug` after configuring the SQL Server adapter profile.
