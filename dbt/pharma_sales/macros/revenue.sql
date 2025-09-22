{% macro revenue_expr(quantity_col, price_col) %}
    ({{ quantity_col }} * {{ price_col }})
{% endmacro %}
