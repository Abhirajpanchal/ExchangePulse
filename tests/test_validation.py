from exchangepulse.validation import validate_market_frame

def test_valid_frame_passes(valid_market_frame):
    assert validate_market_frame(valid_market_frame) == []

def test_duplicate_key_is_detected(valid_market_frame):
    frame = valid_market_frame.copy()
    frame.loc[1, "Date"] = frame.loc[0, "Date"]
    assert any("Duplicate" in error for error in validate_market_frame(frame))

def test_invalid_ohlc_is_detected(valid_market_frame):
    frame = valid_market_frame.copy()
    frame.loc[0, "High"] = 90
    assert any("invalid OHLC" in error for error in validate_market_frame(frame))

def test_missing_column_is_detected(valid_market_frame):
    assert "Volume" in validate_market_frame(valid_market_frame.drop(columns=["Volume"]))[0]
