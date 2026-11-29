CREATE OR ALTER PROCEDURE silver.usp_validate_daily_prices
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (
        SELECT 1 FROM silver.fact_daily_prices
        WHERE security_id IS NULL OR trading_date IS NULL
           OR high_price < low_price OR volume < 0
    )
        THROW 51000, 'Silver data quality validation failed.', 1;
    IF EXISTS (
        SELECT security_id, trading_date
        FROM silver.fact_daily_prices
        GROUP BY security_id, trading_date
        HAVING COUNT(*) > 1
    )
        THROW 51001, 'Duplicate security/date key found.', 1;
END;
GO
