SELECT
    product_id,
    name        AS product_name,
    price,
    billing_cycle,
    CASE
        WHEN billing_cycle = 1  THEN price
        WHEN billing_cycle = 12 THEN ROUND(price / 12, 2)
    END AS monthly_price
FROM {{ source('saas_raw', 'product_info') }}