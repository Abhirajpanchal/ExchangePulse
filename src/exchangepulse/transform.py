import pandas as pd
def build_silver_frame(frame: pd.DataFrame, securities: pd.DataFrame) -> pd.DataFrame:
    """Map Bronze rows to the documented Silver fact-table shape."""
    data=frame.copy(); refs=securities[["security_id","symbol"]].copy()
    # Extract the exchange-local calendar date from the source timestamp string.
    # Parsing the full timezone-aware series can fail when DST creates mixed UTC offsets.
    data["trading_date"]=pd.to_datetime(data["Date"].astype(str).str.slice(0,10),errors="coerce").dt.date
    data=data.merge(refs,on="symbol",how="left",validate="many_to_one")
    if data["security_id"].isna().any():
        unknown=sorted(data.loc[data["security_id"].isna(),"symbol"].unique()); raise ValueError(f"Unknown symbols: {unknown}")
    rename={"Open":"open_price","High":"high_price","Low":"low_price","Close":"close_price","Adj Close":"adjusted_close","Volume":"volume","Dividends":"dividends","Stock Splits":"stock_splits"}; data=data.rename(columns=rename)
    for col in ["open_price","high_price","low_price","close_price","adjusted_close","dividends","stock_splits"]:
        if col not in data: data[col]=0
        data[col]=pd.to_numeric(data[col],errors="coerce")
    data["volume"]=pd.to_numeric(data["volume"],errors="coerce").astype("Int64")
    data["extracted_at_utc"]=pd.to_datetime(data["extracted_at_utc"],utc=True,errors="coerce")
    cols=["security_id","symbol","trading_date","open_price","high_price","low_price","close_price","adjusted_close","volume","dividends","stock_splits","extracted_at_utc"]
    return data[cols].sort_values(["security_id","trading_date"]).reset_index(drop=True)
