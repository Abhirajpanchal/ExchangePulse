# ExchangePulse

ExchangePulse is a financial market data pipeline I built to practise working with real market data and the tools used in data engineering.

The project downloads historical stock prices, validates the incoming data, prepares it for analytical storage, and includes the SQL, dbt and Azure components needed to build an analytics layer.

The initial dataset covers five US stocks: AAPL, MSFT, NVDA, AMZN and TSLA.

## How the pipeline works

```mermaid
flowchart TD
    A["Yahoo Finance<br/>Daily OHLCV data"] --> B["Python ingestion"]
    B --> C["Batch creation<br/>CSV snapshots + manifest"]
    C --> D["Bronze<br/>Raw batch storage"]
    D --> E["Validation and transformation"]
    E --> F["Silver<br/>Azure SQL"]
    F --> G["dbt staging models"]
    G --> H["Gold analytics marts"]

    H --> I["Daily returns"]
    H --> J["Moving averages"]
    H --> K["Stock summaries"]

    L["pytest"] --> M["GitHub Actions"]
    N["Azure Data Factory<br/>Starter template"] -.-> B
```

The diagram shows the intended end-to-end architecture. The local Python ingestion and transformation workflow is implemented. Azure deployment and orchestration components still need to be configured and tested in a real Azure environment.

## What I worked on

**1. Market data ingestion**

- Downloaded daily historical price data using Python and `yfinance`.
- Configured five stock symbols.
- Added batch IDs and manifests to keep track of individual ingestion runs.
- Included retry handling for failed downloads.
- Kept previous successful output files safe when a new batch fails.

**2. Data validation and transformation**

- Checked the incoming schema and required fields.
- Checked for missing values and duplicate security/date combinations.
- Validated OHLC price relationships and negative trading volume.
- Standardized the raw data into a Silver-ready structure.

**3. Data storage**

- Added an ADLS Gen2 upload implementation for Bronze data.
- Created Azure SQL scripts for the Silver layer.
- Implemented a key-based `MERGE` approach to avoid duplicate price records.

**4. Analytics with dbt**

The dbt project contains staging models and Gold models for:

- Daily stock returns.
- 7-session and 30-session moving averages.
- Stock-level summary statistics.

**5. Testing and automation**

- Added unit tests for ingestion, validation and transformation.
- Configured GitHub Actions to run the test suite on pushes and pull requests.

## Technology used

| Area | Tools |
|---|---|
| Language | Python |
| Data source | Yahoo Finance / yfinance |
| Data processing | Pandas |
| Database | Azure SQL |
| Data lake | Azure Data Lake Storage Gen2 |
| Transformation | dbt |
| Orchestration | Azure Data Factory template |
| Infrastructure | Azure Bicep |
| Testing | pytest |
| CI | GitHub Actions |

## Running locally

Clone the repository:

```bash
git clone https://github.com/Abhirajpanchal/ExchangePulse.git
cd ExchangePulse
```

Create and activate a virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -e ".[test]"
```

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Run ingestion and validation:

```powershell
python -m exchangepulse.cli ingest
python -m exchangepulse.cli validate
```

To run the local pipeline, which performs a fresh market data download:

```powershell
python scripts/run_local_pipeline.py
```

Run tests:

```powershell
pytest
```

## Current project status

The Python ingestion, validation and transformation code is implemented, with unit tests included.

The repository also contains the Azure integration code, SQL scripts, dbt models, Bicep infrastructure definition and an Azure Data Factory pipeline template.

However, I have not deployed the Azure infrastructure or verified the complete cloud pipeline end-to-end. Azure SQL loading, dbt execution against Azure SQL and Data Factory orchestration require additional configuration and deployment.

I have kept this distinction explicit rather than presenting deployment templates as a working cloud environment.

For a more detailed breakdown, see [`docs/LEVEL_STATUS.md`](docs/LEVEL_STATUS.md) and [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## Data source note

The project uses Yahoo Finance through `yfinance`. This is an unofficial interface, not an official exchange feed. The dataset contains daily OHLCV data, not individual trades or order-book events.

---

**Repository:** [ExchangePulse](https://github.com/Abhirajpanchal/ExchangePulse)
