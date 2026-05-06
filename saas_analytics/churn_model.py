from google.cloud import bigquery
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score, RocCurveDisplay
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import matplotlib.pyplot as plt

# ── 1. Load with observation window ──────────────────────────────────────────
# Observation point: 180 days after signup
# Label: did they churn AFTER day 180?
# Features: only what's knowable AT day 180

client = bigquery.Client(project='saas-analytics-494905')

df = client.query("""
WITH obs AS (
    SELECT
        f.customer_id,
        f.product_id,
        f.signup_date,
        f.cancel_date,
        f.age,
        EXTRACT(YEAR  FROM f.signup_date) AS signup_year,
        EXTRACT(MONTH FROM f.signup_date) AS signup_month_num,
        DATE_ADD(f.signup_date, INTERVAL 180 DAY) AS obs_date,
        CASE
            WHEN f.cancel_date IS NULL THEN 0
            WHEN f.cancel_date > DATE_ADD(f.signup_date, INTERVAL 180 DAY) THEN 1
            ELSE 0
        END AS churned_after_obs
    FROM `saas-analytics-494905.saas_marts.fct_churn_features` f
    WHERE f.cancel_date IS NULL
       OR f.cancel_date >= DATE_ADD(f.signup_date, INTERVAL 180 DAY)
),
cases_at_obs AS (
    SELECT
        f.customer_id,
        COUNT(c.case_id)                AS cases_in_first_180d,
        COUNT(DISTINCT c.reason)        AS unique_reasons_180d,
        COUNT(DISTINCT c.channel)       AS channels_used_180d,
        MIN(DATE_DIFF(c.case_date, f.signup_date, DAY)) AS days_to_first_case
    FROM `saas-analytics-494905.saas_marts.fct_churn_features` f
    LEFT JOIN `saas-analytics-494905.saas_marts.stg_cases` c
        ON c.customer_id = f.customer_id
        AND c.case_date <= DATE_ADD(f.signup_date, INTERVAL 180 DAY)
    GROUP BY f.customer_id, f.signup_date
)
SELECT
    o.customer_id,
    o.age,
    o.signup_year,
    o.signup_month_num,
    CASE o.product_id WHEN 'prd_1' THEN 1 ELSE 0 END AS is_annual,
    COALESCE(ca.cases_in_first_180d, 0)   AS cases_in_first_180d,
    COALESCE(ca.unique_reasons_180d, 0)   AS unique_reasons_180d,
    COALESCE(ca.channels_used_180d, 0)    AS channels_used_180d,
    COALESCE(ca.days_to_first_case, 999)  AS days_to_first_case,
    CASE WHEN ca.cases_in_first_180d > 0 THEN 1 ELSE 0 END AS had_case_180d,
    o.churned_after_obs                   AS churned
FROM obs o
JOIN cases_at_obs ca USING (customer_id)
""").to_dataframe()

print(f"Loaded {len(df):,} rows | Churn rate: {df['churned'].mean():.1%}")
print(df[['churned','cases_in_first_180d','days_to_first_case','age']].groupby('churned').mean().round(2))

# ── 2. Features (zero leakage) ────────────────────────────────────────────────
features = [
    'age', 'signup_year', 'signup_month_num', 'is_annual',
    'cases_in_first_180d', 'unique_reasons_180d', 'channels_used_180d',
    'days_to_first_case', 'had_case_180d'
]

X = df[features]
y = df['churned']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

# ── 3. Models ─────────────────────────────────────────────────────────────────
from sklearn.utils.class_weight import compute_sample_weight

models = {
    'Logistic Regression': Pipeline([
        ('scaler', StandardScaler()),
        ('clf', LogisticRegression(max_iter=2000, random_state=42,
                                   class_weight='balanced'))
    ]),
    'Random Forest': RandomForestClassifier(
        n_estimators=200, max_depth=6, random_state=42, n_jobs=-1,
        class_weight='balanced'),
    'Gradient Boosting': GradientBoostingClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.05, random_state=42)
}

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
results = {}

for name, model in models.items():
    # pass sample weights for Gradient Boosting, class_weight handles the rest
    if name == 'Gradient Boosting':
        sw = compute_sample_weight('balanced', y_train)
        model.fit(X_train, y_train, sample_weight=sw)
    else:
        model.fit(X_train, y_train)

    auc = roc_auc_score(y_test, model.predict_proba(X_test)[:,1])
    results[name] = auc
    print(f"\n{name} — AUC: {auc:.3f}")
    print(classification_report(y_test, model.predict(X_test)))
    RocCurveDisplay.from_estimator(
        model, X_test, y_test,
        ax=axes[0], name=f'{name} ({auc:.2f})')

# ── 4. Feature importance (best model) ───────────────────────────────────────
best_name = max(results, key=results.get)
best_model = models[best_name]
clf = best_model.named_steps['clf'] if hasattr(best_model, 'named_steps') else best_model

if hasattr(clf, 'feature_importances_'):
    imp = pd.Series(clf.feature_importances_, index=features).sort_values()
    imp.plot(kind='barh', ax=axes[1], color='#378ADD')
    axes[1].set_title(f'Feature Importance — {best_name}')
    axes[1].set_xlabel('Importance score')

plt.tight_layout()
plt.savefig('churn_model_results.png', dpi=150, bbox_inches='tight')
plt.show()
print(f"\nBest model: {best_name} — AUC {results[best_name]:.3f}")
print("Saved: churn_model_results.png")

# ── 5. Write clean predictions back ──────────────────────────────────────────
best = models[best_name]
df['churn_probability'] = best.predict_proba(X[features])[:,1]
df['churn_risk'] = pd.cut(df['churn_probability'],
    bins=[0,.33,.66,1], labels=['low','medium','high'])

out = df[['customer_id','churn_probability','churn_risk','churned']].copy()
job = client.load_table_from_dataframe(
    out, 'saas-analytics-494905.saas_marts.fct_churn_predictions',
    job_config=bigquery.LoadJobConfig(write_disposition='WRITE_TRUNCATE'))
job.result()
print(f"Predictions written → saas_marts.fct_churn_predictions")
print(df['churn_risk'].value_counts())