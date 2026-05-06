WITH source AS (
    SELECT * FROM {{ source('saas_raw', 'customer_info') }}
)
SELECT
    customer_id,
    age,
    gender,
    CASE
        WHEN age BETWEEN 18 AND 30 THEN '18-30'
        WHEN age BETWEEN 31 AND 45 THEN '31-45'
        WHEN age BETWEEN 46 AND 60 THEN '46-60'
        ELSE '60+'
    END AS age_band
FROM source