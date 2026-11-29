from __future__ import annotations
import os
import pandas as pd

def sql_server_connection_string() -> str:
    required = ["AZURE_SQL_SERVER", "AZURE_SQL_DATABASE", "AZURE_SQL_USERNAME", "AZURE_SQL_PASSWORD"]
    missing = [key for key in required if not os.getenv(key)]
    if missing: raise ValueError(f"Missing SQL configuration: {', '.join(missing)}")
    driver=os.getenv("AZURE_SQL_DRIVER","ODBC Driver 18 for SQL Server")
    return (f"DRIVER={{{driver}}};SERVER={os.environ['AZURE_SQL_SERVER']};DATABASE={os.environ['AZURE_SQL_DATABASE']};"
            f"UID={os.environ['AZURE_SQL_USERNAME']};PWD={os.environ['AZURE_SQL_PASSWORD']};"
            f"Encrypt={os.getenv('AZURE_SQL_ENCRYPT','yes')};TrustServerCertificate={os.getenv('AZURE_SQL_TRUST_SERVER_CERTIFICATE','no')};")

def load_silver_to_sql_server(frame: pd.DataFrame, table: str = "fact_daily_prices", schema: str = "silver") -> int:
    """Upsert daily bars using a SQL Server staging table and MERGE."""
    try:
        import pyodbc
        from sqlalchemy import create_engine
    except ImportError as exc:
        raise RuntimeError("Install Azure/SQL dependencies with pip install -e .[azure]") from exc
    from urllib.parse import quote_plus
    engine=create_engine("mssql+pyodbc:///?odbc_connect="+quote_plus(sql_server_connection_string()), fast_executemany=True)
    with engine.begin() as conn:
        frame.to_sql("fact_daily_prices_stage",conn,schema=schema,if_exists="replace",index=False)
        conn.exec_driver_sql(f"""MERGE {schema}.{table} AS target
        USING {schema}.fact_daily_prices_stage AS source
        ON target.security_id=source.security_id AND target.trading_date=source.trading_date
        WHEN MATCHED THEN UPDATE SET open_price=source.open_price, high_price=source.high_price,
          low_price=source.low_price, close_price=source.close_price, adjusted_close=source.adjusted_close,
          volume=source.volume, dividends=source.dividends, stock_splits=source.stock_splits,
          extracted_at_utc=source.extracted_at_utc
        WHEN NOT MATCHED THEN INSERT (security_id,trading_date,open_price,high_price,low_price,close_price,adjusted_close,volume,dividends,stock_splits,extracted_at_utc)
          VALUES (source.security_id,source.trading_date,source.open_price,source.high_price,source.low_price,source.close_price,source.adjusted_close,source.volume,source.dividends,source.stock_splits,source.extracted_at_utc);""")
        conn.exec_driver_sql(f"DROP TABLE {schema}.fact_daily_prices_stage")
    engine.dispose(); return len(frame)
