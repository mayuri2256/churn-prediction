# Interview & Resume Notes (keep for yourself, optional to upload)

## Resume bullets (numbers are real for this project)
- Built an end-to-end churn prediction pipeline on 7,043 customers; compared Logistic Regression, Random Forest and Gradient Boosting with 5-fold CV and tuned with GridSearchCV (ROC-AUC 0.80).
- Tuned the decision threshold to 0.30 using precision-recall analysis, reaching 71% recall on churners.
- Identified contract type, monthly charges and tenure as top churn drivers via permutation importance; deployed a Streamlit app giving risk scores and retention actions.

Say in interviews that the dataset is synthetic and that you can swap in the Kaggle Telco dataset.

## Questions to prepare
1. Why ROC-AUC, precision and recall instead of accuracy? (28.7% churn is imbalanced; accuracy hides missed churners.)
2. Why threshold 0.30? (Cost of missing a churner > cost of a wasted offer.)
3. Why a pipeline? (Imputation and encoding are fit only on training folds, so there is no leakage.)
4. Why is the baseline about as good as boosting? (Synthetic data with mostly linear effects.)
5. How would you improve it? (Real data, SHAP, cost-based threshold, monitoring drift, calibration.)
6. What is permutation importance? (Drop in score when a feature is shuffled.)
