WITH source AS (
    SELECT * FROM {{ source('saas_raw', 'customer_product') }}
)
SELECT
    customer_id,
    product                                         AS product_id,
    DATE_TRUNC(DATE(signup_date_time), MONTH)       AS signup_month,
    DATE(signup_date_time)                          AS signup_date,
    CASE
        WHEN cancel_date_time = 'NA' THEN NULL
        ELSE DATE(SAFE.PARSE_TIMESTAMP('%Y-%m-%d %H:%M:%S', cancel_date_time))
    END AS cancel_date,
    CASE
        WHEN cancel_date_time = 'NA' THEN 'active'
        ELSE 'churned'
    END AS status
FROM source