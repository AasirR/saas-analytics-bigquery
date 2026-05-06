WITH base AS (
    SELECT
        customer_id,
        DATE_TRUNC(signup_date, MONTH)  AS cohort_month,
        cancel_date
    FROM {{ ref('stg_subscriptions') }}
),
cohort_sizes AS (
    SELECT cohort_month, COUNT(*) AS cohort_size
    FROM base
    GROUP BY cohort_month
),
month_numbers AS (
    SELECT
        customer_id,
        cohort_month,
        DATE_DIFF(
            COALESCE(cancel_date, DATE('2022-01-01')),
            cohort_month, MONTH
        ) AS months_active
    FROM base
),
unnested AS (
    SELECT
        cohort_month,
        mn AS month_number,
        COUNT(*) AS retained
    FROM month_numbers
    CROSS JOIN UNNEST(GENERATE_ARRAY(0, LEAST(months_active - 1, 24))) AS mn
    GROUP BY cohort_month, month_number
)
SELECT
    u.cohort_month,
    u.month_number,
    u.retained,
    s.cohort_size,
    ROUND(u.retained * 100.0 / s.cohort_size, 1) AS retention_pct
FROM unnested u
JOIN cohort_sizes s USING (cohort_month)