import warnings
from datetime import date

import joblib
import numpy as np
import pandas as pd
from scipy.stats import randint, uniform
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import (GridSearchCV, RandomizedSearchCV, StratifiedKFold,
                                     cross_val_score, train_test_split)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

from src.data import to_md
from src.model_input import make_model_input


warnings.filterwarnings("ignore", message=".*penalty.*")

FP_COST = 15       
FN_COST = 120     



def get_metrics(y_true, prob, threshold=0.5):
    pred = (prob >= threshold).astype(int)
    return {"precision": round(precision_score(y_true, pred, zero_division=0), 4),
            "recall": round(recall_score(y_true, pred), 4),
            "F1": round(f1_score(y_true, pred), 4),
            "ROC AUC": round(roc_auc_score(y_true, prob), 4)}


def confusion_table(y_true, prob, threshold=0.5):
    tn, fp, fn, tp = confusion_matrix(y_true, (prob >= threshold).astype(int)).ravel()
    return pd.DataFrame({"": ["actual no refund", "actual refund"],
                         "predicted no refund": [tn, fn], "predicted refund": [fp, tp]})



def clean_params(params):
    return {name: round(float(v), 4) if isinstance(v, float) else int(v) for name, v in params.items()}


if __name__ == "__main__":
    report = "# Modelling report\n\n## 1. Customer segments\n\n"
    report += open("docs/segment_tables.md").read()

    
    
    df = pd.read_csv("data/processed/orders_model.csv")
    X = make_model_input(df)
    y = df["refund_requested"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)
    split = pd.DataFrame({
        "part": ["train", "test"],
        "orders": [len(y_train), len(y_test)],
        "no refund": [(y_train == 0).sum(), (y_test == 0).sum()],
        "refund": [y_train.sum(), y_test.sum()],
        "refund rate (%)": [round(y_train.mean() * 100, 3), round(y_test.mean() * 100, 3)]})
    report += "\n## 2. Split\n\n" + to_md(split)

    
    always_no = accuracy_score(y_test, np.zeros(len(y_test)))
    report += "\n## 3. Baselines\n\n"
    report += f"Accuracy of always predicting no refund: {always_no:.4f} (it finds 0 refunds).\n"

    
    models = {
        "Logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, random_state=42)),
        "Random forest": RandomForestClassifier(n_estimators=300, oob_score=True, random_state=42, n_jobs=-1),
        "XGBoost": XGBClassifier(random_state=42, eval_metric="logloss"),
    }
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    rows, gaps, cv_means = [], [], {}
    for name, model in models.items():
        cv = cross_val_score(model, X_train, y_train, cv=folds, scoring="roc_auc")
        model.fit(X_train, y_train)
        cv_means[name] = cv.mean()
        prob = model.predict_proba(X_test)[:, 1]
        rows.append({"model": name, **get_metrics(y_test, prob),
                     "CV AUC mean": round(cv.mean(), 4), "CV AUC std": round(cv.std(), 4)})
        
        train_auc = roc_auc_score(y_train, model.predict_proba(X_train)[:, 1])
        gap = train_auc - cv.mean()
        gaps.append({"model": name, "train AUC": round(train_auc, 4), "CV AUC": round(cv.mean(), 4),
                     "gap": round(gap, 4), "suggests overfitting": "yes" if gap > 0.05 else "no"})
        report += f"\nConfusion matrix, {name} (threshold 0.5):\n\n" + to_md(confusion_table(y_test, prob))
    report += "\n## 4. Model comparison and cross-validation\n\n" + to_md(pd.DataFrame(rows))
    report += "\nTraining score against cross-validated score (we call a gap above 0.05 overfitting):\n\n"
    report += to_md(pd.DataFrame(gaps))

    
    grid = GridSearchCV(
        RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
        {"max_depth": [4, 6, 10], "min_samples_leaf": [5, 15, 30]},
        scoring="roc_auc", cv=folds).fit(X_train, y_train)
    search = RandomizedSearchCV(
        XGBClassifier(random_state=42, eval_metric="logloss"),
        {"n_estimators": randint(50, 300), "max_depth": randint(1, 5),
         "learning_rate": uniform(0.02, 0.15), "subsample": uniform(0.6, 0.4),
         "min_child_weight": randint(1, 15)},
        n_iter=25, scoring="roc_auc", cv=folds, random_state=42).fit(X_train, y_train)

    tuned = {"Tuned random forest": grid, "Tuned XGBoost": search}
    rows, matrices = [], ""
    for name, s in tuned.items():
        prob = s.best_estimator_.predict_proba(X_test)[:, 1]
        rows.append({"model": name, "combinations": len(s.cv_results_["params"]), "best_params": clean_params(s.best_params_),
                     "CV AUC": round(s.best_score_, 4), **get_metrics(y_test, prob)})
        matrices += f"\nConfusion matrix, {name} (threshold 0.5):\n\n" + to_md(confusion_table(y_test, prob))
    report += "\n## 5. Tuning\n\n" + to_md(pd.DataFrame(rows)) + matrices

    
    champion_name = max(tuned, key=lambda n: tuned[n].best_score_)
    champion_search = tuned[champion_name]
    champion = champion_search.best_estimator_
    baseline_name = max(cv_means, key=cv_means.get)
    baseline = models[baseline_name]
    report += (f"\nChampion: **{champion_name}**, picked from the tuned models by CV AUC "
               f"({champion_search.best_score_:.4f}), not by test score.\n"
               f"Best untuned model by CV AUC: {baseline_name} ({cv_means[baseline_name]:.4f}).\n")

    
    prob = champion.predict_proba(X_test)[:, 1]
    rows = []
    for t in [0.2, 0.3, 0.4, 0.5]:
        tn, fp, fn, tp = confusion_matrix(y_test, (prob >= t).astype(int)).ravel()
        m = get_metrics(y_test, prob, t)
        rows.append({"threshold": t, "TN": tn, "FP": fp, "FN": fn, "TP": tp,
                     "precision": m["precision"], "recall": m["recall"], "F1": m["F1"],
                     "cost (INR)": fp * FP_COST + fn * FN_COST})
    cost_table = pd.DataFrame(rows).astype(object)
    best = min(rows, key=lambda r: r["cost (INR)"])
    threshold = best["threshold"]
    report += "\n## 6. Threshold and cost\n\n" + to_md(cost_table)
    report += (f"\nCheapest threshold: **{threshold}** (INR {best['cost (INR)']}). It is RISK_THRESHOLD in src/predict.py.\n"
               "Limitation: this threshold was chosen on the test set, as the brief asks, "
               "so the cost on new orders may be higher.\n")

    
    rows = []
    for penalty in ["l2", "l1"]:
        lr = make_pipeline(StandardScaler(), LogisticRegression(
            penalty=penalty, C=0.1, solver="liblinear", random_state=42)).fit(X_train, y_train)
        coef = lr[-1].coef_[0]
        removed = list(X.columns[coef == 0])
        rows.append({"penalty": penalty.upper(), "zero coefficients": len(removed),
                     "total": len(coef), "removed features": ", ".join(removed) or "none"})
    report += "\n## 7. Regularization and interpretation\n\nSolver: liblinear, C = 0.1 for both.\n\n"
    report += to_md(pd.DataFrame(rows))

    
    forest = models["Random forest"]
    top10 = pd.Series(forest.feature_importances_, index=X.columns).nlargest(10)
    perm = permutation_importance(forest, X_test, y_test, scoring="roc_auc",
                                  n_repeats=20, random_state=42, n_jobs=-1)
    perm_mean = pd.Series(perm.importances_mean, index=X.columns)
    perm_std = pd.Series(perm.importances_std, index=X.columns)
    table = pd.DataFrame({"feature": top10.index, "impurity importance": top10.round(4).values,
                          "permutation (AUC drop)": perm_mean[top10.index].round(4).values,
                          "permutation std": perm_std[top10.index].round(4).values})
    
    table["real signal"] = ["yes" if perm_mean[f] > perm_std[f] else "no" for f in top10.index]
    report += f"\nRandom forest out-of-bag score (accuracy): {forest.oob_score_:.4f}\n\n" + to_md(table)

    
    tier2 = X_test["city_tier_Tier-2"] == 1
    pred = (prob >= threshold).astype(int)
    rows = []
    for name, mask in [("Metro", ~tier2), ("Tier-2", tier2)]:
        rows.append({"group": name, "test orders": int(mask.sum()), "refunds": int(y_test[mask].sum()),
                     "predicted risky": round(pred[mask].mean(), 4),
                     "recall": round(recall_score(y_test[mask], pred[mask]), 4),
                     "precision": round(precision_score(y_test[mask], pred[mask], zero_division=0), 4)})
    gap = {"group": "absolute gap", "test orders": "", "refunds": ""}
    for c in ["predicted risky", "recall", "precision"]:
        gap[c] = round(abs(rows[0][c] - rows[1][c]), 4)
    report += f"\n## 8. Fairness at threshold {threshold}\n\n" + to_md(pd.DataFrame(rows + [gap]))
    report += "\nThe gaps are only indicative because Tier-2 has few refunds in the test set.\n"

   
    joblib.dump(baseline, "models/model_v1.pkl")
    joblib.dump(champion, "models/model_v2.pkl")
    base_m = get_metrics(y_test, baseline.predict_proba(X_test)[:, 1])
    champ_m = get_metrics(y_test, prob)
    base_params = {"Logistic regression": "C=1.0, L2, StandardScaler",
                   "Random forest": "n_estimators=300", "XGBoost": "defaults"}[baseline_name]
    champ_params = str(clean_params(champion_search.best_params_))
    registry = pd.DataFrame([
        {"file": "model_v1.pkl", "training data": "data/processed/orders_model.csv", "model": baseline_name,
         "key hyperparameters": base_params, "test ROC AUC": base_m["ROC AUC"],
         "test F1 (0.5)": base_m["F1"], "date": date.today()},
        {"file": "model_v2.pkl", "training data": "data/processed/orders_model.csv", "model": champion_name,
         "key hyperparameters": champ_params, "test ROC AUC": champ_m["ROC AUC"],
         "test F1 (0.5)": champ_m["F1"], "date": date.today()}])
    text = "# Model registry\n\n" + to_md(registry)
    text += f"\nmodel_v2 is used at RISK_THRESHOLD = {threshold}, where its test F1 is {best['F1']}.\n"
    open("models/model_registry.md", "w").write(text)

    report += "\n" + open("docs/modelling_notes.md").read()
    open("docs/modelling_report.md", "w").write(report)
    print(report)
    print("Set RISK_THRESHOLD in src/predict.py to", threshold)
