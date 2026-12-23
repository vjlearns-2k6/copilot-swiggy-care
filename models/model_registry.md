# Model registry

| file | training data | model | key hyperparameters | test ROC AUC | test F1 (0.5) | date |
|---|---|---|---|---|---|---|
| model_v1.pkl | data/processed/orders_model.csv | Logistic regression | C=1.0, L2, StandardScaler | 0.7901 | 0.3429 | 2026-12-23 |
| model_v2.pkl | data/processed/orders_model.csv | Tuned XGBoost | {'learning_rate': 0.0343, 'max_depth': 3, 'min_child_weight': 7, 'n_estimators': 111, 'subsample': 0.7301} | 0.7799 | 0.3462 | 2026-12-23 |

model_v2 is used at RISK_THRESHOLD = 0.2, where its test F1 is 0.4149.
