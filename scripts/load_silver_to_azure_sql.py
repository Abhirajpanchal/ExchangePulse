from pathlib import Path
import pandas as pd
from exchangepulse.database import load_silver_to_sql_server

if __name__ == "__main__":
    path = Path("data/processed/silver_daily_prices.csv")
    if not path.exists():
        raise SystemExit("Silver file missing. Run scripts/prepare_silver.py first.")
    frame = pd.read_csv(path, parse_dates=["trading_date", "extracted_at_utc"])
    loaded = load_silver_to_sql_server(frame)
    print(f"Loaded/updated {loaded} Silver rows in Azure SQL.")
