{{ config(materialized='table') }}

with f as (select * from {{ ref('fact_sales') }}),
     p as (select * from {{ ref('dim_product') }})
select
  p.product_name,
  p.product_class,
  sum(f.sales_amount) as revenue
from f
join p on f.product_id = p.product_id
group by 1,2
order by revenue desc
