from pathlib import Path
import pandas as pd
from .config import settings
from .ingestion import run_ingestion
from .validation import validate_directory
from .transform import build_silver_frame

def run_local_pipeline() -> dict:
    """Run the local ingestion -> validation -> Silver-file workflow."""
    raw_dir = settings.data_dir / "raw"
    ingestion = run_ingestion(raw_dir, settings.symbols, settings.period, settings.interval)
    if ingestion["status"] != "SUCCESS":
        raise RuntimeError(f"Ingestion batch failed: {ingestion['batch_id']}")
    report = validate_directory(raw_dir)
    if report.empty or (report["status"] != "PASS").any():
        raise RuntimeError("Raw market data validation failed")
    report_path = settings.data_dir / "reports" / "data_quality_report.csv"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(report_path, index=False)
    securities = pd.read_csv(Path(__file__).resolve().parents[2] / "config" / "securities.csv")
    frames = [pd.read_csv(path) for path in sorted(raw_dir.glob("*_daily.csv"))]
    silver = build_silver_frame(pd.concat(frames, ignore_index=True), securities)
    silver_path = settings.data_dir / "processed" / "silver_daily_prices.csv"
    silver_path.parent.mkdir(parents=True, exist_ok=True)
    silver.to_csv(silver_path, index=False)
    return {"batch_id": ingestion["batch_id"], "records": len(silver), "quality_report": str(report_path), "silver_file": str(silver_path)}
