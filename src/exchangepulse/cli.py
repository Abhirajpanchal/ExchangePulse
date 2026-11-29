from __future__ import annotations
import argparse, logging
from pathlib import Path
import pandas as pd
from .config import settings
from .ingestion import run_ingestion
from .validation import validate_directory

def main() -> None:
    parser=argparse.ArgumentParser(prog="exchangepulse",description="ExchangePulse data engineering CLI")
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("ingest",help="Download historical market data")
    v=sub.add_parser("validate",help="Validate latest raw CSV files")
    v.add_argument("--output",default="data/reports/data_quality_report.csv")
    args=parser.parse_args()
    logging.basicConfig(level=logging.INFO,format="%(asctime)s | %(levelname)s | %(message)s")
    if args.command=="ingest":
        result=run_ingestion(settings.data_dir/"raw",settings.symbols,settings.period,settings.interval)
        logging.info("Batch %s: %s (%s records)",result["batch_id"],result["status"],result["total_records"])
        if result["status"]!="SUCCESS": raise SystemExit(1)
    elif args.command=="validate":
        report=validate_directory(settings.data_dir/"raw"); Path(args.output).parent.mkdir(parents=True,exist_ok=True); report.to_csv(args.output,index=False)
        print(report.to_string(index=False))
        if not report.empty and (report["status"]!="PASS").any(): raise SystemExit(1)
