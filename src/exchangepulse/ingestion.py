from __future__ import annotations
import json, logging, shutil, time, uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
import pandas as pd
REQUIRED_COLUMNS = ["symbol", "Date", "Open", "High", "Low", "Close", "Adj Close", "Volume", "Dividends", "Stock Splits", "extracted_at_utc"]
def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()
def download_symbol(symbol: str, period: str = "5y", interval: str = "1d") -> pd.DataFrame:
    """Download daily OHLCV data using yfinance (an unofficial Yahoo Finance interface)."""
    import yfinance as yf
    frame = yf.Ticker(symbol).history(period=period, interval=interval, auto_adjust=False, actions=True, timeout=30)
    if frame.empty: raise RuntimeError(f"No market data returned for {symbol}")
    frame = frame.reset_index()
    if "Date" not in frame.columns and "Datetime" in frame.columns: frame = frame.rename(columns={"Datetime": "Date"})
    frame.insert(0, "symbol", symbol)
    frame["extracted_at_utc"] = utc_now()
    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing: raise ValueError(f"Provider schema changed for {symbol}; missing columns: {missing}")
    return frame[REQUIRED_COLUMNS]
def run_ingestion(output_dir: Path, symbols: tuple[str, ...], period: str = "5y", interval: str = "1d", downloader: Callable | None = None, retries: int = 3, retry_delay: float = 2.0) -> dict:
    """Create immutable batch snapshots and update latest files only after a full successful batch."""
    downloader = downloader or download_symbol
    output_dir = Path(output_dir); output_dir.mkdir(parents=True, exist_ok=True)
    batch_id = f"batch_{datetime.now(timezone.utc):%Y%m%d_%H%M%S}_{uuid.uuid4().hex[:6]}"
    batch_dir = output_dir / "batches" / batch_id; batch_dir.mkdir(parents=True, exist_ok=False)
    batch_started = utc_now()
    results = []; logger = logging.getLogger("exchangepulse")
    for symbol in symbols:
        for attempt in range(1, retries + 1):
            try:
                frame = downloader(symbol, period, interval)
                if frame.empty: raise ValueError("Downloaded dataset is empty")
                path = batch_dir / f"{symbol}_daily.csv"; frame.to_csv(path, index=False)
                results.append({"symbol": symbol, "status": "SUCCESS", "records": len(frame), "file": path.name})
                logger.info("SUCCESS %s: %s records", symbol, len(frame)); break
            except Exception as exc:
                logger.warning("Attempt %s/%s failed for %s: %s", attempt, retries, symbol, exc)
                if attempt == retries: results.append({"symbol": symbol, "status": "FAILED", "error": str(exc)})
                else: time.sleep(retry_delay)
    ok = [r for r in results if r["status"] == "SUCCESS"]; bad = [r for r in results if r["status"] == "FAILED"]
    status = "SUCCESS" if len(ok) == len(symbols) else "FAILED"
    manifest = {"batch_id": batch_id, "status": status, "started_at_utc": batch_started, "completed_at_utc": utc_now(), "source": "Yahoo Finance via yfinance (unofficial interface)", "period": period, "interval": interval, "symbols": list(symbols), "successful_symbols": len(ok), "failed_symbols": len(bad), "total_records": sum(r.get("records", 0) for r in ok), "results": results}
    (batch_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    if status == "SUCCESS":
        staged = []
        for result in ok:
            temp = output_dir / f".{result['symbol']}_daily.csv.tmp"; shutil.copy2(batch_dir / result["file"], temp); staged.append((temp, output_dir / result["file"]))
        for temp, destination in staged: temp.replace(destination)
    return manifest
