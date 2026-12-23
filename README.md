# Swiggy Care Copilot

## Overview
A customer-care system for food delivery. It predicts refund risk, sorts support
tickets, answers policy questions and joins these in one agent.
All data is synthetic. No real Swiggy customer data is used.

## Setup
    pip install -r requirements.txt

## How to reproduce
Run these from the main project folder, in this order:

    python src/generate_data.py
    python src/data.py
    python src/features.py
    python src/eda.py

## Repository layout
- data/raw: files made by the generator, never edited
- data/processed: cleaned files and feature files
- src: Python code
- models: saved models
- prompts: the system prompt
- docs: reports
- notebooks: optional exploration

## Versions used
- Python 3.13.18
- NumPy 2.4.6
- pandas 2.2.3

## Results summary

| Part | measure | value |
|---|---|---|
| B | Tuned XGBoost, CV ROC AUC | 0.7739 |
| B | Tuned XGBoost, test ROC AUC | 0.7799 |
| B | Tuned XGBoost, test precision / recall / F1 at 0.5 | 0.9474 / 0.2118 / 0.3462 |
| B | Tuned XGBoost, test precision / recall / F1 at 0.2 | 0.3786 / 0.4588 / 0.4149 |
| B | Test cost at 0.2 | INR 6480 |
| C | TF-IDF + logistic regression, macro-F1 | 0.9388 |
| C | MiniLM + network, macro-F1 | 0.9779 |
| D | section chunks, hit@1 / hit@3 | 10/12 (83.3%) / 11/12 (91.7%) |
| D | fixed chunks, hit@1 / hit@3 | 10/12 (83.3%) / 11/12 (91.7%) |
| D | keyword baseline, hit@1 / hit@3 | 5/12 (41.7%) / 6/12 (50.0%) |

## Model card

- **Intended use:** show the care team which orders may lead to a refund request, so that they can check them early. It runs after delivery, because it needs the actual delivery time. It must not be used to reject a refund.
- **Data:** 4,000 synthetic orders and 900 synthetic tickets from a generator script. No real customer data is used.
- **Metrics:** at the threshold 0.2 the model finds 46% of the test refunds, and 38% of the orders that it flags are real refunds.
- **Fairness:** the model flags 11.2% of Metro and 19.3% of Tier-2 orders (gap 0.0808). The recall gap is 0.1228 and the precision gap is 0.096. Tier-2 has only 18 refunds in the test set, so these gaps are only indicative.
- **Known limitations:**
  - The model misses many refunds, so it cannot replace the care team.
  - The threshold was chosen on the test set, so the real cost may be higher.
  - Cleaning values and customer segments were calculated on all rows, including test rows.
  - The policy search wrongly refuses 0 of 12 test questions. The mock LLM repeats only the best policy, so a wrong search gives a wrong answer.
  - Everything was tested on synthetic data only.
- **Human oversight:** a person must review every order that is flagged as high risk before any refund is rejected (policy P12). A person must also decide when a customer disputes an answer.

## Monitoring and retraining

| Signal | Value in this data | Trigger for retraining |
|---|---|---|
| Refund rate | 10.7% of orders | above 14% or below 8% for two weeks in a row |
| Delivery delay | 8.6% of orders are 30 or more minutes late | the share doubles, or the median delay changes by more than 5 minutes for a week |
| Ticket category mix | 16.7% for each category | one category goes above 30% of the tickets in a week |
| Model quality | test ROC AUC 0.7799 | ROC AUC falls by more than 0.05 on a month of new orders |

When policies.md changes, the policy store must be rebuilt with `python -m src.rag`. No model training is needed for that.

## Versioning

- **Git:** source code, prompts, reports, README and requirements.txt. These are small text files.
- **DVC (or a similar tool):** data/raw, data/processed and the files in models. In a real project they become large and change often. Here they are small, and the brief asks for them in the repository, so they are in Git.
- **Why a model cannot be reproduced from code alone:** A trained model depends on the training dataset, preprocessing steps, selected features, model architecture, hyperparameters, random seed and software-library versions. Even when the source code remains unchanged, changes in these inputs can produce different model parameters and predictions. Therefore, Swiggy Care Copilot should maintain versioned datasets, model files, preprocessing logic and environment requirements to support reproducibility and reliable comparison between model versions.

## Responsible AI checklist

| Item | Status | Where or why |
|---|---|---|
| Data representativeness | not met | the data is synthetic, so it may not match real customers |
| Missing data and outliers handled | met | docs/data_audit.md, src/data.py |
| Bias evaluated on all groups | not met | only Metro and Tier-2 were compared (docs/modelling_report.md, section 8). Age, membership and payment groups were not checked |
| Stability under cross-validation | met | docs/modelling_report.md, section 4 |
| Explainability | met | docs/modelling_report.md, section 7, and the agent trace in docs/agent_report.md |
| Privacy | met | no real customer data and no secrets in the repository |
| Human oversight for high-risk decisions | met | the rule in the Model card above. It is a written rule, the code does not enforce it |
| Continuous monitoring | not met | the plan is written above, but no live monitoring runs yet |
