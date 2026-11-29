from pathlib import Path
import pandas as pd
from exchangepulse.transform import build_silver_frame

if __name__ == "__main__":
    raw_dir = Path("data/raw")
    securities = pd.read_csv("config/securities.csv")
    frames = [pd.read_csv(path) for path in sorted(raw_dir.glob("*_daily.csv"))]
    if not frames:
        raise SystemExit("No latest raw CSVs found. Run ingestion first.")
    silver = build_silver_frame(pd.concat(frames, ignore_index=True), securities)
    output = Path("data/processed/silver_daily_prices.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    silver.to_csv(output, index=False)
    print(f"Prepared {len(silver)} Silver records: {output}")
