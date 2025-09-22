select * from {{ source('staging','stg_sales_raw') }}
