"""Generate a synthetic telecom customer dataset (7,043 rows) with realistic churn patterns.

The data is SYNTHETIC (created for this portfolio project), so it can be shared freely.
Churn is driven by tenure, contract type, monthly charges, services and payment method.
"""
import os, pathlib; os.chdir(pathlib.Path(__file__).resolve().parents[1])  # always run from project root
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 7043

gender = rng.choice(["Male", "Female"], N)
senior = rng.choice([0, 1], N, p=[0.84, 0.16])
partner = rng.choice(["Yes", "No"], N, p=[0.48, 0.52])
dependents = rng.choice(["Yes", "No"], N, p=[0.30, 0.70])
contract = rng.choice(["Month-to-month", "One year", "Two year"], N, p=[0.55, 0.21, 0.24])
tenure = np.where(
    contract == "Month-to-month", rng.integers(1, 40, N),
    np.where(contract == "One year", rng.integers(6, 60, N), rng.integers(12, 73, N)),
)
internet = rng.choice(["DSL", "Fiber optic", "No"], N, p=[0.34, 0.44, 0.22])
phone = np.where(rng.random(N) < 0.90, "Yes", "No")

def addon(p):
    v = rng.choice(["Yes", "No"], N, p=[p, 1 - p])
    return np.where(internet == "No", "No internet service", v)

online_security = addon(0.30)
tech_support = addon(0.30)
streaming_tv = addon(0.45)
paperless = rng.choice(["Yes", "No"], N, p=[0.59, 0.41])
payment = rng.choice(
    ["Electronic check", "Mailed check", "Bank transfer", "Credit card"], N, p=[0.34, 0.23, 0.22, 0.21]
)

base = np.select([internet == "DSL", internet == "Fiber optic", internet == "No"], [45, 80, 20])
monthly = base + (streaming_tv == "Yes") * 10 + (tech_support == "Yes") * 5 + (phone == "Yes") * 8
monthly = np.round(monthly + rng.normal(0, 5, N), 2).clip(18.25, 118.75)
total = np.round(monthly * tenure + rng.normal(0, 20, N), 2).clip(18.8)

z = (
    -1.0
    + 1.1 * (contract == "Month-to-month")
    - 1.2 * (contract == "Two year")
    - 0.035 * tenure
    + 0.018 * (monthly - 65)
    + 0.55 * (internet == "Fiber optic")
    + 0.45 * (payment == "Electronic check")
    - 0.5 * (online_security == "Yes")
    - 0.5 * (tech_support == "Yes")
    + 0.25 * senior
    + 0.2 * (paperless == "Yes")
    - 0.2 * (partner == "Yes")
    + rng.normal(0, 0.6, N)
)
churn = (rng.random(N) < 1 / (1 + np.exp(-z))).astype(int)

df = pd.DataFrame({
    "customerID": [f"C{100000 + i}" for i in range(N)],
    "gender": gender, "SeniorCitizen": senior, "Partner": partner, "Dependents": dependents,
    "tenure": tenure, "PhoneService": phone, "InternetService": internet,
    "OnlineSecurity": online_security, "TechSupport": tech_support, "StreamingTV": streaming_tv,
    "Contract": contract, "PaperlessBilling": paperless, "PaymentMethod": payment,
    "MonthlyCharges": monthly, "TotalCharges": total, "Churn": np.where(churn == 1, "Yes", "No"),
})
# Add a few realistic data-quality issues to demonstrate cleaning
df.loc[rng.choice(N, 11, replace=False), "TotalCharges"] = np.nan
os.makedirs("data", exist_ok=True)
df.to_csv("data/churn_data.csv", index=False)
print(df.shape, "churn rate:", round(churn.mean() * 100, 1), "%")
