# ExchangePulse architecture

ExchangePulse is a beginner-friendly financial market data engineering portfolio project. The data flow is:

1. **Source:** daily historical OHLCV data retrieved from Yahoo Finance through `yfinance` (an unofficial interface; not an exchange-authorized feed).
2. **Ingestion:** Python downloads each configured ticker, creates a unique batch folder and manifest, retries transient failures, and updates latest CSV files only after all tickers in the batch succeed.
3. **Bronze:** immutable batch CSV snapshots are retained locally and can be uploaded to an ADLS Gen2 filesystem using `azure-storage-file-datalake` and `DefaultAzureCredential`.
4. **Silver:** Python standardizes records and maps symbols to `dim_security`; Azure SQL stores `fact_daily_prices` with `(security_id, trading_date)` as the primary key.
5. **Gold:** dbt models create daily returns, 7/30-session moving averages and stock summary marts.
6. **Orchestration:** the included Azure Data Factory pipeline is a deployment template. Function App endpoints, linked services, datasets, and copy mappings must be configured before publishing.
7. **Quality/CI:** pytest covers ingestion, validation and transformation logic; GitHub Actions runs tests on pushes and pull requests.

## Local vs cloud status

The Python pipeline and tests can run locally. Azure integration modules, Bicep and ADF definitions are included but require a real Azure subscription, resource deployment, credentials, network rules and service configuration before they can be executed end-to-end. The ADF JSON is a starter pipeline definition and must be validated in the target Data Factory after linked services and datasets are created.
