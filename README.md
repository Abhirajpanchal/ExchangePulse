# ExchangePulse

**Azure-Based Financial Market Data Engineering Platform** — a portfolio project demonstrating Python ingestion, data quality, relational modelling, dbt analytics and Azure deployment patterns.

## Current capabilities

- Download daily historical bars for AAPL, MSFT, NVDA, AMZN and TSLA using Python/yfinance.
- Store each run as a batch snapshot with a manifest; retry failures and protect the latest files from failed batches.
- Validate schema, nulls, duplicate security/date keys, OHLC relationships and negative volume.
- Transform raw rows to the documented Silver table shape.
- Upload batch files to ADLS Gen2 using Azure identity when credentials and a storage account are available.
- Create Azure SQL Silver tables and load records using a key-based MERGE.
- Build dbt staging models and Gold analytics for returns, moving averages and stock summaries.
- Include Azure Bicep resource definitions, an ADF orchestration template and GitHub Actions tests.

## Quick start (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[test]"
Copy-Item .env.example .env
python -m exchangepulse.cli ingest
python -m exchangepulse.cli validate
python scripts/run_local_pipeline.py  # runs a fresh live download; use only when ready
pytest
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.

## Project structure

```text
src/exchangepulse/       Python ingestion, validation, transformation, Azure and SQL modules
scripts/                 Simple script entry points
config/                  Security reference data
sql/                     Azure SQL schemas, seed data and validation procedure
dbt/                     dbt project, staging models and Gold marts
azure/bicep/             Azure resource deployment template
azure/data_factory/      ADF pipeline starter definition
tests/                   Deterministic unit tests (synthetic fixtures only)
docs/                    Architecture, source, database, dbt and status documentation
.github/workflows/       CI test workflow
```

## Azure setup (when a subscription is available)

1. Create a resource group.
2. Deploy `azure/bicep/main.bicep` after choosing globally unique storage and SQL server names. Review SQL SKU and regional availability/cost before deployment.
3. Enable an appropriate identity and grant it Storage Blob Data Contributor (or narrower required permissions) on the storage account.
4. Configure local authentication with `az login` and set `AZURE_STORAGE_ACCOUNT_NAME` or `AZURE_STORAGE_ACCOUNT_URL`, plus `AZURE_STORAGE_FILESYSTEM`.
5. Install cloud extras: `pip install -e ".[azure]"`.
6. Upload batch files with `upload_directory_to_adls(Path("data/raw"))` from Python.
7. Run `sql/001_create_schemas.sql`, `002_seed_securities.sql` and `003_validation_procedure.sql` against Azure SQL.
8. Configure `AZURE_SQL_*` variables and run the Silver transformation/load from your prepared market data.
9. Install dbt Core and the community SQL Server adapter; validate adapter compatibility and configure `~/.dbt/profiles.yml` from `dbt/profiles.example.yml`.
10. In Data Factory, create the linked services/datasets referenced by the pipeline JSON, deploy the ingestion and dbt Function App endpoints, map source columns to Silver staging, then validate and publish the pipeline.

**Cost caution:** Azure credits and budget alerts do not guarantee a hard spending cap. Review pricing, set budgets/alerts, use the lowest suitable tier, and delete resources when not in use. The included Bicep SQL SKU is a starting example, not a cost guarantee.

## Important data-source note

Yahoo Finance accessed via `yfinance` is an unofficial interface, not an official exchange feed. Check the provider's terms and redistribution rights. The project handles daily OHLCV bars, not individual trades or order-book events.

## Honest project status

The repository contains Azure deployment code and integration modules, but those cloud resources have not been deployed or end-to-end tested without an Azure subscription. Local tests validate Python logic only. See `docs/LEVEL_STATUS.md` before describing project completion in a résumé or interview.
