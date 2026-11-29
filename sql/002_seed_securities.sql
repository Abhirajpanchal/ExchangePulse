MERGE silver.dim_security AS target
USING (VALUES
 (1,'AAPL','Apple Inc.','NASDAQ','USD'),
 (2,'MSFT','Microsoft Corporation','NASDAQ','USD'),
 (3,'NVDA','NVIDIA Corporation','NASDAQ','USD'),
 (4,'AMZN','Amazon.com Inc.','NASDAQ','USD'),
 (5,'TSLA','Tesla Inc.','NASDAQ','USD')
) AS source(security_id,symbol,company_name,exchange,currency)
ON target.security_id=source.security_id
WHEN MATCHED THEN UPDATE SET symbol=source.symbol, company_name=source.company_name, exchange=source.exchange, currency=source.currency
WHEN NOT MATCHED THEN INSERT (security_id,symbol,company_name,exchange,currency) VALUES (source.security_id,source.symbol,source.company_name,source.exchange,source.currency);
GO
