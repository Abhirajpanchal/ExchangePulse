from __future__ import annotations
import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv
ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
@dataclass(frozen=True)
class Settings:
    symbols: tuple[str, ...] = tuple(s.strip().upper() for s in os.getenv("EXCHANGEPULSE_SYMBOLS", "AAPL,MSFT,NVDA,AMZN,TSLA").split(",") if s.strip())
    period: str = os.getenv("EXCHANGEPULSE_PERIOD", "5y")
    interval: str = os.getenv("EXCHANGEPULSE_INTERVAL", "1d")
    data_dir: Path = ROOT / os.getenv("EXCHANGEPULSE_DATA_DIR", "data")
settings = Settings()
