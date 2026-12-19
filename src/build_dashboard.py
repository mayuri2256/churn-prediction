"""Build the interactive HTML dashboard from the scored dataset."""
import os, pathlib; os.chdir(pathlib.Path(__file__).resolve().parents[1])  # always run from project root
import json
import pandas as pd

d = pd.read_csv("powerbi/churn_scored.csv")
rows = [[r.customerID, r.Contract, r.InternetService, r.TenureBand, r.SeniorCitizen, r.PaymentMethod,
         int(r.Churned), round(float(r.MonthlyCharges), 2), r.RiskTier, round(float(r.ChurnProbability), 3), int(r.tenure)]
        for r in d.itertuples()]
html = open("dashboard/template.html", encoding="utf-8").read().replace("__DATA__", json.dumps(rows, separators=(",", ":")))
open("dashboard/churn_dashboard.html", "w", encoding="utf-8").write(html)
print("Dashboard written: dashboard/churn_dashboard.html", len(rows), "rows")
