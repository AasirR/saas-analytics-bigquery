WITH subs AS (
    SELECT * FROM {{ ref('stg_subscriptions') }}
),
customers AS (
    SELECT * FROM {{ ref('stg_customers') }}
),
products AS (
    SELECT * FROM {{ ref('stg_products') }}
),
case_agg AS (
    SELECT
        customer_id,
        COUNT(*)                 AS total_cases,
        COUNT(DISTINCT reason)   AS unique_reasons,
        COUNT(DISTINCT channel)  AS channels_used,
        MIN(case_date)           AS first_case_date,
        MAX(case_date)           AS last_case_date
    FROM {{ ref('stg_cases') }}
    GROUP BY customer_id
)
SELECT
    s.customer_id,
    s.product_id,
    p.product_name,
    p.monthly_price,
    s.signup_month,
    s.signup_date,
    s.cancel_date,
    s.status,
    DATE_DIFF(
        COALESCE(s.cancel_date, DATE('2022-01-01')),
        s.signup_date, DAY)                         AS tenure_days,
    c.age,
    c.age_band,
    c.gender,
    COALESCE(ca.total_cases, 0)                     AS total_cases,
    COALESCE(ca.unique_reasons, 0)                  AS unique_reasons,
    COALESCE(ca.channels_used, 0)                   AS channels_used,
    DATE_DIFF(ca.first_case_date, s.signup_date, DAY) AS days_to_first_case,
    CASE WHEN s.status = 'churned' THEN 1 ELSE 0 END  AS churned
FROM subs s
JOIN customers c  USING (customer_id)
JOIN products p   ON s.product_id = p.product_id
LEFT JOIN case_agg ca USING (customer_id)