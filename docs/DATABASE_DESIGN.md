# Database design

## Silver dimension: `silver.dim_security`
`security_id INT` primary key; `symbol VARCHAR(10)` unique and not null; `company_name VARCHAR(150)` not null; `exchange VARCHAR(50)`; `currency CHAR(3)`.

## Silver fact: `silver.fact_daily_prices`
One row per security and trading date. Composite primary key `(security_id, trading_date)`, foreign key to `dim_security`. Stores OHLC, adjusted close, volume, dividends, stock splits and UTC extraction timestamp. Decimal prices use `DECIMAL(18,6)`; volume uses `BIGINT`.

The SQL scripts create schemas/tables, seed five reference securities and add a basic validation stored procedure. The Python SQL loader uses a staging table and `MERGE` for repeatable loads. Configure the target schema and permissions before running it.
