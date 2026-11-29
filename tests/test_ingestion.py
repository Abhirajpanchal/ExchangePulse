import json
import pandas as pd
from exchangepulse.ingestion import run_ingestion

def test_successful_batch_updates_latest_files(tmp_path, valid_market_frame):
    def fake_downloader(symbol, period, interval):
        frame = valid_market_frame.copy(); frame["symbol"] = symbol
        return frame
    result = run_ingestion(tmp_path, ("AAPL", "MSFT"), downloader=fake_downloader, retries=1)
    assert result["status"] == "SUCCESS"
    assert result["total_records"] == 4
    assert (tmp_path / "AAPL_daily.csv").exists()
    manifest = json.loads((tmp_path / "batches" / result["batch_id"] / "manifest.json").read_text())
    assert manifest["successful_symbols"] == 2

def test_failed_batch_does_not_replace_latest(tmp_path, valid_market_frame):
    old = tmp_path / "AAPL_daily.csv"; old.write_text("old-version")
    def fake_downloader(symbol, period, interval):
        if symbol == "MSFT": raise RuntimeError("test failure")
        return valid_market_frame
    result = run_ingestion(tmp_path, ("AAPL", "MSFT"), downloader=fake_downloader, retries=1)
    assert result["status"] == "FAILED"
    assert old.read_text() == "old-version"
