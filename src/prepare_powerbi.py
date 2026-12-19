"""Clean data, score every customer with the trained model, build the Power BI dataset and insights report."""
import os, pathlib; os.chdir(pathlib.Path(__file__).resolve().parents[1])  # always run from project root
import json, joblib
import numpy as np, pandas as pd

df = pd.read_csv("data/churn_data.csv")
# ---- Cleaning ----
n_missing = int(df["TotalCharges"].isna().sum())
df["TotalCharges"] = df["TotalCharges"].fillna(df["MonthlyCharges"] * df["tenure"])
df = df.drop_duplicates("customerID")
for c in [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]:
    df[c] = df[c].astype(str).str.strip()
# ---- Feature engineering for BI ----
df["Churned"] = (df["Churn"] == "Yes").astype(int)
df["TenureBand"] = pd.cut(df["tenure"], [0, 12, 24, 48, 72], labels=["0-12 mo", "13-24 mo", "25-48 mo", "49-72 mo"]).astype(str)
df["ChargeBand"] = pd.cut(df["MonthlyCharges"], [0, 40, 70, 100, 200], labels=["Low (<40)", "Medium (40-70)", "High (70-100)", "Premium (100+)"]).astype(str)
df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
# ---- Model scoring ----
b = joblib.load("models/churn_model.joblib")
X = df[b["columns"]].copy(); X["SeniorCitizen"] = (X["SeniorCitizen"] == "Yes").astype(int)
df["ChurnProbability"] = b["pipeline"].predict_proba(X)[:, 1].round(4)
thr = b["threshold"]
df["RiskTier"] = np.select([df["ChurnProbability"] >= 0.5, df["ChurnProbability"] >= thr], ["High", "Medium"], "Low")
os.makedirs("powerbi", exist_ok=True); os.makedirs("reports", exist_ok=True)
df.to_csv("powerbi/churn_scored.csv", index=False)

# ---- Insights ----
def rate(col): return (df.groupby(col)["Churned"].mean() * 100).round(1)
overall = df["Churned"].mean() * 100
lost_rev = df.loc[df.Churned == 1, "MonthlyCharges"].sum()
active = df[df.Churned == 0]
risk_act = active[active.RiskTier == "High"]
r = {k: rate(k).to_dict() for k in ["Contract", "TenureBand", "InternetService", "PaymentMethod", "TechSupport", "OnlineSecurity", "ChargeBand"]}
md = f"""# Business Insights Report: Customer Churn

**Dataset:** {len(df):,} customers (synthetic telecom data). **Missing values fixed:** {n_missing} `TotalCharges` rows (filled with MonthlyCharges x tenure).

## Headline numbers
- Overall churn rate: **{overall:.1f}%** ({int(df.Churned.sum()):,} customers)
- Monthly recurring revenue lost to churn: **${lost_rev:,.0f}** per month (about ${lost_rev*12:,.0f} a year)
- Active customers flagged **High risk** by the model: **{len(risk_act):,}**, worth **${risk_act.MonthlyCharges.sum():,.0f}** monthly revenue

## Where churn is concentrated
| Segment | Churn rate (%) |
|---|---|
| Month-to-month contract | {r['Contract']['Month-to-month']} |
| One-year contract | {r['Contract']['One year']} |
| Two-year contract | {r['Contract']['Two year']} |
| Tenure 0-12 months | {r['TenureBand']['0-12 mo']} |
| Tenure 49-72 months | {r['TenureBand']['49-72 mo']} |
| Fiber optic internet | {r['InternetService']['Fiber optic']} |
| No internet | {r['InternetService']['No']} |
| Electronic check payers | {r['PaymentMethod']['Electronic check']} |
| Credit card payers | {r['PaymentMethod']['Credit card']} |
| Tech support: Yes / No | {r['TechSupport']['Yes']} / {r['TechSupport']['No']} |
| Online security: Yes / No | {r['OnlineSecurity']['Yes']} / {r['OnlineSecurity']['No']} |

## Recommendations
1. **Move customers off month-to-month.** Offer a discount or free add-on for a 12-month plan; contract type is the strongest driver (see `images/06_feature_importance.png`).
2. **Protect the first year.** Run onboarding calls and check-ins for customers in their first 12 months.
3. **Bundle Online Security and Tech Support** for new and fiber customers; both are linked to lower churn.
4. **Push auto-pay** (bank transfer / card) with a small incentive for electronic-check customers.
5. **Work the high-risk list.** `powerbi/churn_scored.csv` contains each customer's churn probability and risk tier; start retention calls with the {len(risk_act):,} active High-risk customers, highest monthly charges first.

## Caveat
The data is synthetic, so the percentages illustrate the method and are not real market figures. Churn probabilities are scored on all customers, including those the model was trained on.
"""
open("reports/BUSINESS_INSIGHTS.md", "w").write(md)
print(md[:1500]); print(df.RiskTier.value_counts().to_dict(), df.shape)
