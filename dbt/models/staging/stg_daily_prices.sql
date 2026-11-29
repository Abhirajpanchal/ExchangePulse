with source_data as (
    select * from {{ source('silver', 'fact_daily_prices') }}
), cleaned as (
    select
        security_id,
        cast(trading_date as date) as trading_date,
        cast(open_price as decimal(18,6)) as open_price,
        cast(high_price as decimal(18,6)) as high_price,
        cast(low_price as decimal(18,6)) as low_price,
        cast(close_price as decimal(18,6)) as close_price,
        cast(adjusted_close as decimal(18,6)) as adjusted_close,
        cast(volume as bigint) as volume,
        cast(dividends as decimal(18,6)) as dividends,
        cast(stock_splits as decimal(18,6)) as stock_splits
    from source_data
)
select * from cleaned
