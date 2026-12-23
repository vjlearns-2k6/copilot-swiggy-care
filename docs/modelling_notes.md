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
