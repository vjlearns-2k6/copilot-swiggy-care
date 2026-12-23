# Modelling report

## 1. Customer segments

### Choosing K

| K | inertia | silhouette |
|---|---|---|
| 2 | 1473.63 | 0.5337 |
| 3 | 465.91 | 0.7 |
| 4 | 362.45 | 0.5825 |
| 5 | 305.3 | 0.577 |
| 6 | 260.36 | 0.4918 |

### Segment profiles

| segment | name | customers | orders_last_90d | avg_order_value_inr | customer_tenure_days | refund_rate_percent |
|---|---|---|---|---|---|---|
| 0 | New or occasional | 366 | 2.22 | 325.95 | 60.99 | 11.41 |
| 1 | Frequent regulars | 412 | 14.0 | 278.58 | 704.57 | 9.9 |
| 2 | Premium spenders | 270 | 5.12 | 740.0 | 510.99 | 12.78 |

## 2. Split

| part | orders | no refund | refund | refund rate (%) |
|---|---|---|---|---|
| train | 3200 | 2858 | 342 | 10.688 |
| test | 800 | 715 | 85 | 10.625 |

## 3. Baselines

Accuracy of always predicting no refund: 0.8938 (it finds 0 refunds).

Confusion matrix, Logistic regression (threshold 0.5):

|  | predicted no refund | predicted refund |
|---|---|---|
| actual no refund | 713 | 2 |
| actual refund | 67 | 18 |

Confusion matrix, Random forest (threshold 0.5):

|  | predicted no refund | predicted refund |
|---|---|---|
| actual no refund | 714 | 1 |
| actual refund | 67 | 18 |

Confusion matrix, XGBoost (threshold 0.5):

|  | predicted no refund | predicted refund |
|---|---|---|
| actual no refund | 706 | 9 |
| actual refund | 67 | 18 |

## 4. Model comparison and cross-validation

| model | precision | recall | F1 | ROC AUC | CV AUC mean | CV AUC std |
|---|---|---|---|---|---|---|
| Logistic regression | 0.9 | 0.2118 | 0.3429 | 0.7901 | 0.7636 | 0.0245 |
| Random forest | 0.9474 | 0.2118 | 0.3462 | 0.7386 | 0.739 | 0.0257 |
| XGBoost | 0.6667 | 0.2118 | 0.3214 | 0.7105 | 0.7153 | 0.0287 |

Training score against cross-validated score (we call a gap above 0.05 overfitting):

| model | train AUC | CV AUC | gap | suggests overfitting |
|---|---|---|---|---|
| Logistic regression | 0.7867 | 0.7636 | 0.023 | no |
| Random forest | 1.0 | 0.739 | 0.261 | yes |
| XGBoost | 1.0 | 0.7153 | 0.2847 | yes |

## 5. Tuning

| model | combinations | best_params | CV AUC | precision | recall | F1 | ROC AUC |
|---|---|---|---|---|---|---|---|
| Tuned random forest | 9 | {'max_depth': 10, 'min_samples_leaf': 30} | 0.7618 | 1.0 | 0.1882 | 0.3168 | 0.7792 |
| Tuned XGBoost | 25 | {'learning_rate': 0.0343, 'max_depth': 3, 'min_child_weight': 7, 'n_estimators': 111, 'subsample': 0.7301} | 0.7739 | 0.9474 | 0.2118 | 0.3462 | 0.7799 |

Confusion matrix, Tuned random forest (threshold 0.5):

|  | predicted no refund | predicted refund |
|---|---|---|
| actual no refund | 715 | 0 |
| actual refund | 69 | 16 |

Confusion matrix, Tuned XGBoost (threshold 0.5):

|  | predicted no refund | predicted refund |
|---|---|---|
| actual no refund | 714 | 1 |
| actual refund | 67 | 18 |

Champion: **Tuned XGBoost**, picked from the tuned models by CV AUC (0.7739), not by test score.
Best untuned model by CV AUC: Logistic regression (0.7636).

## 6. Threshold and cost

| threshold | TN | FP | FN | TP | precision | recall | F1 | cost (INR) |
|---|---|---|---|---|---|---|---|---|
| 0.2 | 651 | 64 | 46 | 39 | 0.3786 | 0.4588 | 0.4149 | 6480 |
| 0.3 | 693 | 22 | 57 | 28 | 0.56 | 0.3294 | 0.4148 | 7170 |
| 0.4 | 709 | 6 | 63 | 22 | 0.7857 | 0.2588 | 0.3894 | 7650 |
| 0.5 | 714 | 1 | 67 | 18 | 0.9474 | 0.2118 | 0.3462 | 8055 |

Cheapest threshold: **0.2** (INR 6480). It is RISK_THRESHOLD in src/predict.py.
Limitation: this threshold was chosen on the test set, as the brief asks, so the cost on new orders may be higher.

## 7. Regularization and interpretation

Solver: liblinear, C = 0.1 for both.

| penalty | zero coefficients | total | removed features |
|---|---|---|---|
| L2 | 0 | 36 | none |
| L1 | 24 | 36 | city_tier_Metro, city_tier_Tier-2, cuisine_category_North Indian, cuisine_category_South Indian, customer_age, customer_tenure_days, delay_ratio, delivery_distance_km, is_high_value_order, is_weekend, membership_level_code, order_dayofweek, order_month, order_value_inr, payment_mode_Card, payment_mode_Cash on Delivery, payment_mode_Wallet, promised_eta_min, segment_0, segment_1, segment_2, value_per_item, weather_Clear, weather_Rain |

Random forest out-of-bag score (accuracy): 0.9047

| feature | impurity importance | permutation (AUC drop) | permutation std | real signal |
|---|---|---|---|---|
| delay_ratio | 0.11 | 0.0362 | 0.0175 | yes |
| delay_min | 0.1028 | 0.0269 | 0.0155 | yes |
| actual_delivery_min | 0.0918 | 0.0126 | 0.0116 | yes |
| value_per_item | 0.0552 | -0.0073 | 0.0074 | no |
| delivery_distance_km | 0.0549 | -0.0101 | 0.0091 | no |
| avg_order_value_inr | 0.0548 | -0.0029 | 0.0071 | no |
| order_value_inr | 0.0545 | -0.0034 | 0.0077 | no |
| restaurant_rating | 0.054 | 0.0222 | 0.0092 | yes |
| customer_tenure_days | 0.053 | 0.0007 | 0.0046 | no |
| promised_eta_min | 0.0474 | -0.0085 | 0.0096 | no |

## 8. Fairness at threshold 0.2

| group | test orders | refunds | predicted risky | recall | precision |
|---|---|---|---|---|---|
| Metro | 634 | 67 | 0.112 | 0.4328 | 0.4085 |
| Tier-2 | 166 | 18 | 0.1928 | 0.5556 | 0.3125 |
| absolute gap |  |  | 0.0808 | 0.1228 | 0.096 |

The gaps are only indicative because Tier-2 has few refunds in the test set.

## 9. Explanations

**Why I chose K = 3 (two to four sentences, use both measures):**
TODO: Insert the actual inertia and silhouette results for K=2 to K=6. Explain why K=3 provides a reasonable balance between reducing inertia and obtaining a good silhouette score. Do not justify K=3 using either measure alone.

**Why accuracy is a poor measure here (two sentences):**
The refund-request class represents only 10.675% of the dataset, creating a substantial class imbalance. A model that always predicts "no refund" can achieve approximately 89.325% accuracy while failing to identify any refund-risk orders, so accuracy alone is misleading.

**Which models overfit, and by how much:**
TODO: Compare each model's training ROC AUC with its mean 5-fold cross-validation ROC AUC. Report the absolute difference for Logistic Regression, Random Forest and XGBoost.

**Why I tuned with ROC AUC:**
ROC AUC measures how well a model distinguishes refund and non-refund orders across different classification thresholds. It is therefore more informative than accuracy for this imbalanced classification problem and is suitable for comparing models before selecting a decision threshold.

**Do the top features make business sense? (two sentences):**
TODO: Use the actual ten most important Random Forest features and their permutation importance results to explain whether the leading predictors are operationally meaningful.

**Which of the ten features carry no real signal:**
TODO: Identify features with negligible or near-zero permutation importance, even if their Random Forest impurity importance is relatively high.

**Is each fairness gap (predicted risky, recall, precision) acceptable?**
TODO: Insert the Metro and Tier-2 group results, calculate the absolute gap for predicted-risk rate, recall and precision, and state whether each gap is acceptable. Interpret the results cautiously because the Tier-2 group has a relatively small number of positive cases.

**One mitigation I would try:**
If a meaningful fairness gap is observed, I would investigate group-level data quality and representation, review the features contributing to the disparity, and evaluate mitigation approaches such as threshold adjustment or improved training-data representation. Any mitigation would need to be tested for its effect on both fairness and overall predictive performance.
