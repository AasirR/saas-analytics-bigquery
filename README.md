# SaaS Analytics — BigQuery · dbt · Python · Looker Studio

**End-to-end analytics pipeline on 508,932 customer records spanning 5 years of a SaaS subscription business.**

[![Dashboard](https://img.shields.io/badge/Live%20Dashboard-Looker%20Studio-4285F4?logo=googleanalytics)](https://datastudio.google.com/reporting/185afa30-c243-4843-804d-9afa38f1120d)
![BigQuery](https://img.shields.io/badge/BigQuery-Free%20Tier-4285F4?logo=googlebigquery)
![dbt](https://img.shields.io/badge/dbt-Core-FF694B?logo=dbt)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)
![sklearn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn)

---

## Live Dashboard

🔗 [View the Looker Studio Dashboard](https://datastudio.google.com/reporting/185afa30-c243-4843-804d-9afa38f1120d)

---

## Project Summary

| Metric | Value |
|---|---|
| Total customers | 508,932 |
| Active customers | 396,447 (77.9%) |
| Total MRR (Dec 2021) | $43.2M |
| MRR growth | $393K → $43.2M (110× over 59 months) |
| Data range | Jan 2017 – Dec 2021 |
| Products | Annual ($1,200/yr) · Monthly ($125/mo) |

---

## Key Findings

### 1. Revenue is growing but retention is quietly eroding
MRR compounded at ~8.6% per month for 59 consecutive months. But monthly churn doubled from **0.32% in Jan 2017 to 1.43% by Dec 2021**, and 12-month NRR declined from **90.3% to 85.4%**. The business is growing despite a worsening retention problem.

### 2. Product type does not predict churn
Annual vs monthly subscribers retain at virtually identical rates — 77.7% vs 77.5% at month 24. A 0.2pp difference. Product commitment does not drive retention.

### 3. Cohort quality is declining year over year
2017 cohorts retained at 90%+ through month 12. 2020 cohorts retained at only 86% — a 4pp erosion in 3 years. The gap between best and worst cohorts widens from 0.6pp at month 1 to **6.2pp by month 24**.

### 4. Churn is systemic, not individual
Demographics, support volume, and product type show near-zero difference between churned and active customers. Three ML models converged at **AUC ~0.76**, with signup cohort year as the dominant feature. Recommendation: cohort-level onboarding investment, not individual churn intervention.

---

## Stack

```
Raw CSV → BigQuery (saas_raw) → dbt Core (saas_marts) → Python ML → Looker Studio
```

**dbt models:** stg_subscriptions · stg_customers · stg_cases · stg_products · fct_mrr · fct_cohort_retention · fct_churn_features · fct_churn_predictions

---

## Repo Structure

```
saas_analytics/
├── models/
│   ├── staging/
│   │   ├── sources.yml
│   │   ├── schema.yml
│   │   ├── stg_subscriptions.sql
│   │   ├── stg_customers.sql
│   │   ├── stg_cases.sql
│   │   └── stg_products.sql
│   └── marts/
│       ├── fct_mrr.sql
│       ├── fct_cohort_retention.sql
│       └── fct_churn_features.sql
├── churn_model.py
├── dbt_project.yml
└── README.md
```

---

## How to Run

```bash
git clone https://github.com/aasir92/saas-analytics-bigquery
cd saas-analytics-bigquery
pip install dbt-bigquery google-cloud-bigquery pandas scikit-learn matplotlib db-dtypes
gcloud auth application-default login
dbt run
dbt test
python churn_model.py
```

---

## Churn Model Detail

**Observation window:** 180 days post-signup. Features computed only from data available at day 180. Label = churned after day 180. Zero data leakage.

| Model | AUC | Churn Recall |
|---|---|---|
| Logistic Regression | 0.758 | 67% |
| Random Forest | 0.759 | 87% |
| Gradient Boosting | **0.762** | **80%** |

**Risk distribution (478K customers):**

| Tier | Count | % |
|---|---|---|
| High | 97,963 | 20.5% |
| Medium | 219,511 | 45.9% |
| Low | 161,124 | 33.7% |

---

## Author

**Aasir Waseer** — Senior Data Analyst · ML & AI Analytics
[LinkedIn](https://linkedin.com/in/aasir92) · MSc Data Science & AI, University of Moratuwa (2025)# saas-analytics-bigquery
# saas-analytics-bigquery
# saas-analytics-bigquery
