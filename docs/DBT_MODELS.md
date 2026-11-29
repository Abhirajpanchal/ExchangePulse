# dbt models

- `stg_daily_prices`: casts Silver fields to analytics-friendly types.
- `stg_securities`: exposes the security dimension.
- `mart_daily_returns`: calculates adjusted-close daily returns using `LAG`.
- `mart_moving_averages`: calculates 7- and 30-observation moving averages. These windows mean preceding available trading observations, not calendar days.
- `mart_stock_summary`: per-security date coverage, row count, adjusted-price range/average and total volume.

The project uses the community `dbt-sqlserver` adapter. Verify adapter compatibility with your dbt Core version before deployment; adapter maintenance and support are community-led. Copy `profiles.example.yml` to `~/.dbt/profiles.yml` and set secrets through environment variables, never commit them.
