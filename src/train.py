"""Train, compare and evaluate churn models. Saves model, metrics and charts."""
import os, pathlib; os.chdir(pathlib.Path(__file__).resolve().parents[1])  # always run from project root
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, RocCurveDisplay, accuracy_score, f1_score,
                             precision_score, recall_score, roc_auc_score, precision_recall_curve)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

os.makedirs("images", exist_ok=True); os.makedirs("models", exist_ok=True)
sns.set_theme(style="whitegrid", palette="deep")
SEED = 42

# 1. Load & clean -------------------------------------------------------------
df = pd.read_csv("data/churn_data.csv").drop(columns="customerID")
df["Churn"] = (df["Churn"] == "Yes").astype(int)
print("Missing values:\n", df.isna().sum()[df.isna().sum() > 0])
X, y = df.drop(columns="Churn"), df["Churn"]
num = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]
cat = [c for c in X.columns if c not in num]

# 2. EDA charts -----------------------------------------------------------------
fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
y.map({0: "Stayed", 1: "Churned"}).value_counts().plot.pie(ax=ax[0], autopct="%1.1f%%", startangle=90)
ax[0].set_ylabel(""); ax[0].set_title("Churn Distribution")
(df.groupby("Contract")["Churn"].mean() * 100).sort_values().plot.bar(ax=ax[1], color="#e4572e", rot=0)
ax[1].set_title("Churn Rate by Contract (%)"); ax[1].set_xlabel("")
sns.kdeplot(data=df, x="tenure", hue=df["Churn"].map({0: "Stayed", 1: "Churned"}), fill=True, ax=ax[2])
ax[2].set_title("Tenure vs Churn")
plt.tight_layout(); plt.savefig("images/01_eda_overview.png", dpi=130); plt.close()

plt.figure(figsize=(7, 4.5))
sns.heatmap(df[["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen", "Churn"]].corr(), annot=True, cmap="coolwarm", fmt=".2f")
plt.title("Correlation Heatmap"); plt.tight_layout(); plt.savefig("images/02_correlation.png", dpi=130); plt.close()

# 3. Split ------------------------------------------------------------------------
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)

def make_pipe(model, scale=False):
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")),
                          ("sc", StandardScaler() if scale else "passthrough")]), num),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat),
    ])
    return Pipeline([("pre", pre), ("model", model)])

# 4. Compare models with 5-fold CV (ROC-AUC) ---------------------------------------
candidates = {
    "Logistic Regression (baseline)": make_pipe(LogisticRegression(max_iter=1000, class_weight="balanced"), True),
    "Random Forest": make_pipe(RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=SEED, n_jobs=-1)),
    "Gradient Boosting": make_pipe(GradientBoostingClassifier(random_state=SEED)),
}
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
cv_scores = {}
for name, pipe in candidates.items():
    s = cross_val_score(pipe, X_tr, y_tr, cv=cv, scoring="roc_auc")
    cv_scores[name] = round(float(s.mean()), 4)
    print(f"{name}: CV ROC-AUC = {s.mean():.4f} (+/- {s.std():.4f})")

# 5. Tune the best boosting model --------------------------------------------------
grid = GridSearchCV(
    candidates["Gradient Boosting"],
    {"model__n_estimators": [100, 200], "model__learning_rate": [0.05, 0.1], "model__max_depth": [2, 3]},
    cv=cv, scoring="roc_auc", n_jobs=-1,
).fit(X_tr, y_tr)
print("Best params:", grid.best_params_, "CV AUC:", round(grid.best_score_, 4))
final = grid.best_estimator_

# Compare on the hold-out test set
results = {}
fig, ax = plt.subplots(figsize=(6, 5))
for name, pipe in {**{k: v.fit(X_tr, y_tr) for k, v in candidates.items()}, "Tuned Gradient Boosting": final}.items():
    p = pipe.predict_proba(X_te)[:, 1]
    results[name] = round(roc_auc_score(y_te, p), 4)
    RocCurveDisplay.from_predictions(y_te, p, name=f"{name} ({results[name]})", ax=ax)
ax.plot([0, 1], [0, 1], "k--"); ax.set_title("ROC Curves (hold-out test set)")
plt.tight_layout(); plt.savefig("images/03_roc_curves.png", dpi=130); plt.close()

# 6. Threshold analysis: pick threshold that maximises F1 ---------------------------
proba = final.predict_proba(X_te)[:, 1]
prec, rec, thr = precision_recall_curve(y_te, proba)
f1s = 2 * prec[:-1] * rec[:-1] / (prec[:-1] + rec[:-1] + 1e-9)
best_thr = float(thr[np.argmax(f1s)])
plt.figure(figsize=(6.5, 4.5))
plt.plot(thr, prec[:-1], label="Precision"); plt.plot(thr, rec[:-1], label="Recall"); plt.plot(thr, f1s, label="F1")
plt.axvline(best_thr, color="k", ls="--", label=f"Chosen threshold = {best_thr:.2f}")
plt.xlabel("Threshold"); plt.legend(); plt.title("Threshold Analysis")
plt.tight_layout(); plt.savefig("images/04_threshold.png", dpi=130); plt.close()

pred = (proba >= best_thr).astype(int)
fig, ax = plt.subplots(figsize=(4.8, 4.2))
ConfusionMatrixDisplay.from_predictions(y_te, pred, display_labels=["Stayed", "Churned"], cmap="Blues", ax=ax)
ax.set_title("Confusion Matrix"); plt.tight_layout(); plt.savefig("images/05_confusion_matrix.png", dpi=130); plt.close()

# 7. Explainability: permutation importance on original features --------------------
imp = permutation_importance(final, X_te, y_te, scoring="roc_auc", n_repeats=8, random_state=SEED, n_jobs=-1)
imp_df = pd.Series(imp.importances_mean, index=X.columns).sort_values()
plt.figure(figsize=(7, 5.5)); imp_df.tail(10).plot.barh(color="#2a9d8f")
plt.title("Top Churn Drivers (Permutation Importance)"); plt.xlabel("Drop in ROC-AUC when shuffled")
plt.tight_layout(); plt.savefig("images/06_feature_importance.png", dpi=130); plt.close()

# 8. Save artefacts -----------------------------------------------------------------
metrics = {
    "cv_roc_auc": cv_scores, "test_roc_auc": results, "best_params": grid.best_params_,
    "threshold": round(best_thr, 3),
    "final_test": {
        "accuracy": round(accuracy_score(y_te, pred), 4), "precision": round(precision_score(y_te, pred), 4),
        "recall": round(recall_score(y_te, pred), 4), "f1": round(f1_score(y_te, pred), 4),
        "roc_auc": round(roc_auc_score(y_te, proba), 4),
    },
    "top_drivers": imp_df.sort_values(ascending=False).head(6).round(4).to_dict(),
    "churn_rate": round(float(y.mean()), 4), "n_customers": int(len(df)),
}
json.dump(metrics, open("models/metrics.json", "w"), indent=2)
joblib.dump({"pipeline": final, "threshold": best_thr, "columns": list(X.columns)}, "models/churn_model.joblib")
print(json.dumps(metrics, indent=2))
