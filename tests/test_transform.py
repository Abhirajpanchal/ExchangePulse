import pandas as pd
import pytest
from exchangepulse.transform import build_silver_frame

def test_build_silver_frame(valid_market_frame):
    securities = pd.DataFrame({"security_id": [1], "symbol": ["AAPL"]})
    result = build_silver_frame(valid_market_frame, securities)
    assert len(result) == 2
    assert result["security_id"].tolist() == [1, 1]
    assert str(result.loc[0, "trading_date"]) == "2026-01-02"
    assert "close_price" in result.columns

def test_unknown_symbol_fails(valid_market_frame):
    securities = pd.DataFrame({"security_id": [2], "symbol": ["MSFT"]})
    with pytest.raises(ValueError, match="Unknown symbols"):
        build_silver_frame(valid_market_frame, securities)


def test_timezone_offsets_preserve_exchange_local_date(valid_market_frame):
    # The two timestamps deliberately use different UTC offsets to model DST.
    valid_market_frame.loc[1, "Date"] = "2026-07-06 00:00:00-04:00"
    securities = pd.DataFrame({"security_id": [1], "symbol": ["AAPL"]})
    result = build_silver_frame(valid_market_frame, securities)
    assert str(result.loc[1, "trading_date"]) == "2026-07-06"
