# Data source and limitations

- Provider: Yahoo Finance accessed using the third-party `yfinance` Python package.
- Universe: AAPL, MSFT, NVDA, AMZN and TSLA.
- Initial extraction configuration: five years of daily bars, `auto_adjust=False`, `actions=True`.
- Fields: Open, High, Low, Close, Adj Close, Volume, Dividends and Stock Splits, plus symbol and extraction timestamp.
- The project's previously executed dataset contained 1,255 rows per symbol (6,275 total), covering 2021-11-29 through 2026-11-27. These are historical results reported during project development; the ZIP generated from this build does not contain the user's local raw CSV files.

`Close` is the unadjusted closing price; `Adj Close` incorporates relevant corporate actions as represented by the provider. Use adjusted close for adjusted-return calculations. The source is not an official Nasdaq feed, not tick/trade/order-book data, and has no guaranteed SLA. Confirm Yahoo Finance's terms and data redistribution rights before publishing datasets or using the project commercially. Do not commit downloaded raw data unless redistribution is permitted.
