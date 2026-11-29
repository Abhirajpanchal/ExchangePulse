# Interview talking points

- Explain the difference between raw Bronze snapshots, standardized Silver facts and dbt Gold marts.
- Explain why the fact table uses `(security_id, trading_date)` as a composite key.
- Explain idempotency: repeat ingestion writes a new batch snapshot; the latest dataset is updated only after the complete ticker batch succeeds; SQL uses a merge key to update/insert.
- Explain why adjusted close is used for adjusted-return calculations and how it differs from unadjusted close.
- Explain the quality checks and their limitations. Cross-symbol date equality and third-party calendar validation do not prove the provider's prices are correct.
- Be transparent: source is yfinance/Yahoo Finance, an unofficial interface; it is daily OHLCV rather than trade/order-book data.
- Be transparent about cloud status: Azure templates and integration code are in the repo, but actual cloud deployment and end-to-end Azure execution require a subscription and were not performed as part of local testing.
