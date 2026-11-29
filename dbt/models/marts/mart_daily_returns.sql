with prices as (
    select p.security_id, s.symbol, p.trading_date, p.adjusted_close,
           lag(p.adjusted_close) over (partition by p.security_id order by p.trading_date) as previous_adjusted_close
    from {{ ref('stg_daily_prices') }} p
    join {{ ref('stg_securities') }} s on p.security_id = s.security_id
)
select security_id, symbol, trading_date, adjusted_close, previous_adjusted_close,
       case when previous_adjusted_close is null or previous_adjusted_close = 0 then null
            else (adjusted_close / previous_adjusted_close) - 1 end as daily_return
from prices
