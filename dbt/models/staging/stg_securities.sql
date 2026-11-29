select security_id, symbol, company_name, exchange, currency
from {{ source('silver', 'dim_security') }}
