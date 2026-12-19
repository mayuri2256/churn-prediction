# Business Insights Report: Customer Churn

**Dataset:** 7,043 customers (synthetic telecom data). **Missing values fixed:** 11 `TotalCharges` rows (filled with MonthlyCharges x tenure).

## Headline numbers
- Overall churn rate: **28.7%** (2,019 customers)
- Monthly recurring revenue lost to churn: **$153,783** per month (about $1,845,397 a year)
- Active customers flagged **High risk** by the model: **460**, worth **$40,644** monthly revenue

## Where churn is concentrated
| Segment | Churn rate (%) |
|---|---|
| Month-to-month contract | 43.1 |
| One-year contract | 17.0 |
| Two-year contract | 6.0 |
| Tenure 0-12 months | 50.7 |
| Tenure 49-72 months | 4.3 |
| Fiber optic internet | 40.0 |
| No internet | 17.8 |
| Electronic check payers | 32.8 |
| Credit card payers | 27.0 |
| Tech support: Yes / No | 27.8 / 33.3 |
| Online security: Yes / No | 25.0 / 34.4 |

## Recommendations
1. **Move customers off month-to-month.** Offer a discount or free add-on for a 12-month plan; contract type is the strongest driver (see `images/06_feature_importance.png`).
2. **Protect the first year.** Run onboarding calls and check-ins for customers in their first 12 months.
3. **Bundle Online Security and Tech Support** for new and fiber customers; both are linked to lower churn.
4. **Push auto-pay** (bank transfer / card) with a small incentive for electronic-check customers.
5. **Work the high-risk list.** `powerbi/churn_scored.csv` contains each customer's churn probability and risk tier; start retention calls with the 460 active High-risk customers, highest monthly charges first.

## Caveat
The data is synthetic, so the percentages illustrate the method and are not real market figures. Churn probabilities are scored on all customers, including those the model was trained on.
