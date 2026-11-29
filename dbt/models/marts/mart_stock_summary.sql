select p.security_id, s.symbol, s.company_name, min(p.trading_date) as first_trading_date,
       max(p.trading_date) as last_trading_date, count(*) as trading_days,
       min(p.adjusted_close) as min_adjusted_close, max(p.adjusted_close) as max_adjusted_close,
       avg(p.adjusted_close) as average_adjusted_close,
       sum(coalesce(p.volume, 0)) as total_volume
from {{ ref('stg_daily_prices') }} p
join {{ ref('stg_securities') }} s on p.security_id = s.security_id
group by p.security_id, s.symbol, s.company_name
