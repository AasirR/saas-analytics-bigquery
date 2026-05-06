WITH source AS (
    SELECT * FROM {{ source('saas_raw', 'customer_cases') }}
)
SELECT
    case_id,
    customer_id,
    DATE(date_time)                        AS case_date,
    DATE_TRUNC(DATE(date_time), MONTH)     AS case_month,
    channel,
    reason
FROM source