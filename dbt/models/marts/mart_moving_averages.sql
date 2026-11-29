select p.security_id, s.symbol, p.trading_date, p.adjusted_close,
       avg(p.adjusted_close) over (partition by p.security_id order by p.trading_date rows between 6 preceding and current row) as moving_average_7d,
       avg(p.adjusted_close) over (partition by p.security_id order by p.trading_date rows between 29 preceding and current row) as moving_average_30d
from {{ ref('stg_daily_prices') }} p
join {{ ref('stg_securities') }} s on p.security_id = s.security_id
