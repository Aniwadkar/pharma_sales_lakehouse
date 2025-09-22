{{ config(materialized='table') }}

with f as (select * from {{ ref('fact_sales') }}),
     c as (select * from {{ ref('dim_customer') }}),
     d as (select * from {{ ref('dim_date') }})
select
  c.country,
  c.city,
  d.year,
  d.month,
  sum(f.sales_amount) as revenue,
  sum(f.quantity) as units
from f
join c on f.customer_id = c.customer_id
join d on f.date_id = d.date_id
group by 1,2,3,4
order by 5 desc
