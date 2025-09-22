{{ config(materialized='table') }}

with base as (
  select distinct
    cast(year as int) as year,
    month
  from {{ ref('stg_sales_raw') }}
),
month_numbers as (
  select
    year,
    month,
    case 
      when month = 'January' then 1
      when month = 'February' then 2
      when month = 'March' then 3
      when month = 'April' then 4
      when month = 'May' then 5
      when month = 'June' then 6
      when month = 'July' then 7
      when month = 'August' then 8
      when month = 'September' then 9
      when month = 'October' then 10
      when month = 'November' then 11
      when month = 'December' then 12
    end as month_num
  from base
),
calendar as (
  select
    year,
    month,
    to_date(concat(year,'-', to_char(month_num, 'FM00'), '-01'), 'YYYY-MM-DD') as month_date
  from month_numbers
)
select
  {{ dbt_utils.generate_surrogate_key(['year','month']) }} as date_id,
  year,
  month,
  month_date
from calendar
