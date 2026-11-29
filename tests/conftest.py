import pandas as pd
import pytest

@pytest.fixture
def valid_market_frame():
    # Synthetic rows used only as deterministic unit-test fixtures; not presented as market data.
    return pd.DataFrame({
        "symbol": ["AAPL", "AAPL"],
        "Date": ["2026-01-02 00:00:00-05:00", "2026-01-05 00:00:00-05:00"],
        "Open": [100.0, 101.0], "High": [105.0, 106.0], "Low": [99.0, 100.0],
        "Close": [104.0, 105.0], "Adj Close": [104.0, 105.0], "Volume": [1000, 1200],
        "Dividends": [0.0, 0.0], "Stock Splits": [0.0, 0.0],
        "extracted_at_utc": ["2026-01-06T00:00:00+00:00"] * 2,
    })
