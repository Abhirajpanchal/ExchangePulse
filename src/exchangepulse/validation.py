from pathlib import Path
import pandas as pd
PRICE_COLUMNS = ["Open", "High", "Low", "Close", "Adj Close"]
def validate_market_frame(frame: pd.DataFrame) -> list[str]:
    errors=[]; required={"symbol","Date",*PRICE_COLUMNS,"Volume"}; missing=sorted(required-set(frame.columns))
    if missing: return [f"Missing required columns: {missing}"]
    if frame.empty: return ["Dataset is empty"]
    if frame[["symbol","Date"]].isna().any().any(): errors.append("Symbol or Date contains null values")
    if frame.duplicated(["symbol","Date"]).any(): errors.append("Duplicate (symbol, Date) records found")
    numeric=frame.copy()
    for col in PRICE_COLUMNS+["Volume"]:
        numeric[col]=pd.to_numeric(numeric[col],errors="coerce")
        if numeric[col].isna().any(): errors.append(f"{col} contains null or non-numeric values")
    bad=(numeric["High"] < numeric[["Open","Close","Low"]].max(axis=1)) | (numeric["Low"] > numeric[["Open","Close","High"]].min(axis=1)) | (numeric["Volume"] < 0)
    if bad.any(): errors.append(f"{int(bad.sum())} invalid OHLC/volume rows")
    return errors
def validate_directory(raw_dir: Path) -> pd.DataFrame:
    rows=[]
    for path in sorted(Path(raw_dir).glob("*_daily.csv")):
        frame=pd.read_csv(path); errors=validate_market_frame(frame)
        rows.append({"file":path.name,"records":len(frame),"status":"PASS" if not errors else "FAIL","errors":"; ".join(errors)})
    return pd.DataFrame(rows,columns=["file","records","status","errors"])
