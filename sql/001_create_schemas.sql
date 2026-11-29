IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name='silver') EXEC('CREATE SCHEMA silver');
IF NOT EXISTS (SELECT 1 FROM sys.schemas WHERE name='gold') EXEC('CREATE SCHEMA gold');
GO
CREATE TABLE silver.dim_security (
  security_id INT NOT NULL PRIMARY KEY,
  symbol VARCHAR(10) NOT NULL UNIQUE,
  company_name VARCHAR(150) NOT NULL,
  exchange VARCHAR(50) NULL,
  currency CHAR(3) NULL
);
GO
CREATE TABLE silver.fact_daily_prices (
  security_id INT NOT NULL,
  trading_date DATE NOT NULL,
  open_price DECIMAL(18,6) NULL,
  high_price DECIMAL(18,6) NULL,
  low_price DECIMAL(18,6) NULL,
  close_price DECIMAL(18,6) NULL,
  adjusted_close DECIMAL(18,6) NULL,
  volume BIGINT NULL,
  dividends DECIMAL(18,6) NULL,
  stock_splits DECIMAL(18,6) NULL,
  extracted_at_utc DATETIMEOFFSET NULL,
  CONSTRAINT PK_fact_daily_prices PRIMARY KEY (security_id, trading_date),
  CONSTRAINT FK_fact_daily_prices_security FOREIGN KEY (security_id) REFERENCES silver.dim_security(security_id)
);
GO
