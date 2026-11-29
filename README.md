# ExchangePulse

A stock market data engineering project built with Python, SQL, dbt and Azure.

ExchangePulse takes daily historical stock market data and moves it through ingestion, validation and transformation steps to prepare it for analytics.

I built this project to work through the practical parts of a data pipeline: handling external data, keeping track of ingestion batches, checking data quality, preparing structured datasets and designing an analytical layer.

The project currently uses five US-listed stocks:

- Apple (AAPL)
- Microsoft (MSFT)
- NVIDIA (NVDA)
- Amazon (AMZN)
- Tesla (TSLA)

The source is Yahoo Finance, accessed through the Python `yfinance` library.

---

## 1. Pipeline architecture

The project has two parts: a local Python pipeline that can be run on a development machine, and a cloud-oriented architecture using Azure SQL, ADLS Gen2, dbt and Azure Data Factory.

### Local pipeline

The following flow represents the currently implemented local execution path.

```mermaid
flowchart TD
    A["Yahoo Finance<br/>Historical daily market data"]
    B["Python ingestion<br/>yfinance"]
    C["Batch management<br/>Batch ID + JSON manifest"]
    D["Bronze layer<br/>Raw CSV snapshots"]
    E["Data quality validation"]
    F["Quality report<br/>CSV"]
    G["Silver transformation<br/>Python + Pandas"]
    H["Security mapping<br/>securities.csv"]
    I["Silver output<br/>silver_daily_prices.csv"]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|Validation passed| G
    E --> F
    H --> G
    G --> I
```

### Cloud analytics architecture

The following represents the intended cloud extension. These components are included in the repository, but the complete Azure pipeline has not yet been deployed and verified.

```mermaid
flowchart TD
    A["Python ingestion"]
    B["Bronze CSV batches"]
    C["Azure Data Lake Storage Gen2"]
    D["Azure SQL"]
    E["Silver fact table<br/>fact_daily_prices"]
    F["Security dimension<br/>dim_security"]
    G["dbt staging models"]
    H["Gold analytics models"]
    I["Daily returns"]
    J["Moving averages"]
    K["Stock summary"]
    L["Azure Data Factory<br/>Orchestration template"]

    A --> B
    B --> C
    C -.-> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
    H --> J
    H --> K
    L -.-> A
```

The dashed connections represent cloud integration and orchestration work that still needs deployment and configuration. They should not be interpreted as a successfully running cloud workflow.

---

## 2. How the pipeline works

### Step 1 — Market data ingestion

The pipeline retrieves historical daily market data from Yahoo Finance using `yfinance`.

The configured data includes:

- Open, High, Low and Close prices.
- Adjusted closing price.
- Trading volume.
- Dividends.
- Stock splits.
- Extraction timestamp.

The ingestion module is responsible for downloading data for each configured symbol.

It also handles temporary download failures through retries. Each run receives a unique batch ID so that individual executions can be identified and investigated.

**Why this matters:** Data ingestion should be traceable. If a download fails, I want to know which batch failed and which symbols were affected rather than silently replacing the previous dataset.

### Step 2 — Bronze layer: raw data storage

Downloaded records are saved as CSV files inside a batch-specific directory.

A typical directory structure looks like this:

```text
data/
└── raw/
    ├── batches/
    │   └── batch_<timestamp>_<id>/
    │       ├── AAPL_daily.csv
    │       ├── MSFT_daily.csv
    │       ├── NVDA_daily.csv
    │       ├── AMZN_daily.csv
    │       ├── TSLA_daily.csv
    │       └── manifest.json
    │
    ├── AAPL_daily.csv
    ├── MSFT_daily.csv
    ├── NVDA_daily.csv
    ├── AMZN_daily.csv
    └── TSLA_daily.csv
```

The batch directory preserves a snapshot of the downloaded data and the manifest records information such as:

- Batch ID.
- Start and completion timestamps.
- Configured symbols.
- Successful and failed downloads.
- Number of records retrieved.
- Batch status.

The latest CSV files are updated only after all configured symbols have been downloaded successfully. This prevents a partially successful batch from replacing the previous complete set of latest files.

The local batch snapshots form the Bronze layer. An ADLS Gen2 upload implementation is also included for cloud storage.

### Step 3 — Data quality validation

Before preparing the Silver dataset, the pipeline checks the downloaded data.

The current validation logic checks:

| Check | Purpose |
|---|---|
| Required columns | Ensures the expected data structure is present |
| Empty datasets | Rejects files with no records |
| Null values | Checks symbol, date and required numeric fields |
| Duplicate records | Detects duplicate symbol/date combinations |
| Numeric validation | Checks price and volume values |
| OHLC validation | Checks that High and Low are consistent with Open and Close |
| Volume validation | Rejects negative trading volume |

A quality report is generated with the file name, record count, validation status and any errors found.

If validation fails, the local pipeline stops instead of continuing with an invalid dataset.

### Step 4 — Silver layer: data standardization

Once the raw data passes validation, the transformation module prepares it for analytical storage.

The transformation includes:

1. Mapping each stock symbol to its `security_id` using `config/securities.csv`.
2. Converting the source date into a trading date.
3. Renaming price columns into consistent database-friendly names.
4. Converting prices and volumes into appropriate numeric types.
5. Standardizing the extraction timestamp.
6. Sorting records by security and trading date.

The resulting dataset contains fields such as:

```text
security_id
symbol
trading_date
open_price
high_price
low_price
close_price
adjusted_close
volume
dividends
stock_splits
extracted_at_utc
```

The local output is saved as:

```text
data/processed/silver_daily_prices.csv
```

In the cloud-oriented design, this structured data is intended to be stored in Azure SQL using:

- `dim_security` — stock reference information.
- `fact_daily_prices` — daily market price records.

The fact table uses `(security_id, trading_date)` as its primary key. The SQL loader includes a key-based `MERGE` approach to support repeatable loading without creating duplicate records.

### Step 5 — Gold layer: analytical transformations with dbt

The dbt project contains staging models and analytical models built on top of the Silver data.

The Gold models are intended to make the data easier to query and use for analysis.

**Daily returns**

Calculates the daily percentage change using adjusted closing prices:

```text
Daily Return = (Current Adjusted Close / Previous Adjusted Close) - 1
```

The previous price is obtained using the SQL `LAG()` window function, partitioned by security and ordered by trading date.

**Moving averages**

Calculates 7-session and 30-session moving averages to help examine price trends over time.

**Stock summary**

Produces stock-level statistics, including:

- First and last trading dates.
- Number of trading days.
- Minimum adjusted closing price.
- Maximum adjusted closing price.
- Average adjusted closing price.
- Total trading volume.

These models are defined in dbt. They still need to be executed against a configured SQL target before the cloud Gold layer can be considered deployed.

### Step 6 — Orchestration and automation

The repository includes an Azure Data Factory pipeline JSON template.

The intention is to use orchestration to coordinate the ingestion and subsequent processing activities.

However, the current template requires configuration of linked services, datasets, Function App endpoints and copy mappings before it can be published and run in Azure Data Factory.

GitHub Actions is configured separately to run the Python test suite whenever code is pushed or a pull request is opened.

---

## 3. Technology stack

| Component | Technology | Purpose |
|---|---|---|
| Programming | Python | Ingestion, validation and transformation |
| Data source | Yahoo Finance / yfinance | Historical stock data |
| Data processing | Pandas | Dataset manipulation |
| Raw storage | CSV / Azure Data Lake Gen2 | Bronze data |
| Database | Azure SQL | Structured Silver storage |
| SQL transformations | dbt | Staging and Gold models |
| Orchestration | Azure Data Factory | Pipeline orchestration template |
| Infrastructure | Azure Bicep | Infrastructure definitions |
| Testing | pytest | Unit testing |
| CI | GitHub Actions | Automated test execution |

---

## 4. Project structure

```text
ExchangePulse/
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── azure/
│   ├── bicep/
│   └── data_factory/
│
├── config/
│   └── securities.csv
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── reports/
│
├── dbt/
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   └── profiles.example.yml
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATABASE_DESIGN.md
│   ├── DATA_SOURCE.md
│   ├── DBT_MODELS.md
│   ├── INTERVIEW_NOTES.md
│   ├── LEVEL_STATUS.md
│   └── RUNBOOK.md
│
├── scripts/
│   ├── download_market_data.py
│   ├── prepare_silver.py
│   ├── run_local_pipeline.py
│   ├── upload_to_adls.py
│   └── validate_market_data.py
│
├── sql/
│   ├── 001_create_schemas.sql
│   ├── 002_seed_securities.sql
│   └── 003_validation_procedure.sql
│
├── src/
│   └── exchangepulse/
│
├── tests/
│
├── .env.example
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── README.md
```

---

## 5. Running the project locally

### Requirements

- Python 3.11
- Git
- Internet connection for Yahoo Finance data retrieval

Clone the repository:

```powershell
git clone https://github.com/Abhirajpanchal/ExchangePulse.git
cd ExchangePulse
```

Create a virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -e ".[test]"
```

Create a local environment file:

```powershell
Copy-Item .env.example .env
```

Run the complete local pipeline:

```powershell
python scripts/run_local_pipeline.py
```

This runs ingestion, validates the latest raw CSV files, generates a data quality report and prepares the Silver dataset.

The pipeline outputs are written under:

```text
data/raw/
data/reports/data_quality_report.csv
data/processed/silver_daily_prices.csv
```

You can also run the individual ingestion and validation commands:

```powershell
python -m exchangepulse.cli ingest
python -m exchangepulse.cli validate
```

Run the tests:

```powershell
pytest
```

---

## 6. Testing

Unit tests are included for the core Python functionality:

- Market data ingestion.
- Data validation.
- Data transformation.

GitHub Actions runs the test suite on pushes and pull requests.

The test workflow is defined in:

```text
.github/workflows/tests.yml
```

These tests verify the Python application logic. They do not constitute an end-to-end test of deployed Azure resources.

---

## 7. Current implementation status

I have kept the local implementation and cloud deployment status separate.

| Area | Status |
|---|---|
| Python market data ingestion | Implemented |
| Batch IDs and manifests | Implemented |
| Local Bronze batch storage | Implemented |
| Data quality validation | Implemented |
| Local Silver transformation | Implemented |
| ADLS Gen2 upload code | Included; credentials and deployment required |
| Azure SQL schema and loader | Included; database and driver required |
| dbt staging and Gold models | Included; execution target required |
| Azure Bicep infrastructure | Included; deployment not verified |
| Azure Data Factory pipeline | Starter template; configuration required |
| Python unit tests | Included |
| GitHub Actions workflow | Configured |

The full Azure pipeline has not yet been deployed or verified end-to-end. I do not consider the cloud integration complete until the infrastructure is deployed and the data is successfully processed through the cloud workflow.

For more implementation details, see:

- [Architecture](docs/ARCHITECTURE.md)
- [Database design](docs/DATABASE_DESIGN.md)
- [dbt models](docs/DBT_MODELS.md)
- [Level completion status](docs/LEVEL_STATUS.md)
- [Runbook](docs/RUNBOOK.md)

---

## 8. Data source and limitations

This project uses Yahoo Finance through `yfinance`, an unofficial interface. It is not an official exchange-authorized market data feed.

The current dataset contains daily OHLCV records and related corporate-action fields. It is not tick-level data, order-book data or a real-time trading feed.

---

## Repository

[ExchangePulse on GitHub](https://github.com/Abhirajpanchal/ExchangePulse)
