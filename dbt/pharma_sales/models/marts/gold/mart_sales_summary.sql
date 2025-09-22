{{ config(materialized='table') }}

with f as (
  select * from {{ ref('fact_sales') }}
), d as (
  select * from {{ ref('dim_date') }}
)
select
  d.year,
  d.month,
  sum(f.sales_amount) as total_revenue,
  sum(f.quantity) as total_units,
  case when count(*) = 0 then 0 else sum(f.sales_amount)::numeric / nullif(count(*),0) end as aov
from f
join d on f.date_id = d.date_id
group by 1,2
order by 1,2
