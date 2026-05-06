WITH subs AS (
    SELECT * FROM {{ ref('stg_subscriptions') }}
),
products AS (
    SELECT * FROM {{ ref('stg_products') }}
),
month_spine AS (
    SELECT DISTINCT signup_month AS month FROM subs
),
active_per_month AS (
    SELECT
        m.month,
        p.product_name,
        p.monthly_price,
        COUNT(*) AS active_customers
    FROM month_spine m
    JOIN subs s
        ON s.signup_month <= m.month
        AND (s.cancel_date IS NULL OR DATE_TRUNC(s.cancel_date, MONTH) > m.month)
    JOIN products p ON s.product_id = p.product_id
    GROUP BY m.month, p.product_name, p.monthly_price
)
SELECT
    month,
    SUM(monthly_price * active_customers) AS mrr,
    SUM(active_customers)                 AS active_customers
FROM active_per_month
GROUP BY month
ORDER BY month