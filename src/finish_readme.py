import pandas as pd

from src.data import to_md



def table_row(report, first_cell):
    for line in report.split("\n"):
        cells = [c.strip() for c in line.strip("| ").split(" | ")]
        if line.startswith("|") and cells[0] == first_cell:
            return cells
    raise ValueError("Row not found: " + first_cell)


def line_value(report, start):
    for line in report.split("\n"):
        if line.startswith(start):
            return line[len(start):].strip()
    raise ValueError("Line not found: " + start)


if __name__ == "__main__":
    model = open("docs/modelling_report.md").read()
    text = open("docs/text_report.md").read()
    rag = open("docs/rag_report.md").read()
    orders = pd.read_csv("data/processed/orders_clean.csv")

    champion = model.split("Champion: **")[1].split("**")[0]
    threshold = model.split("Cheapest threshold: **")[1].split("**")[0]
    _, _, _, cv_auc, precision, recall, f1, auc = table_row(model, champion)
    cost = table_row(model, threshold)
    metro, tier2, gap = [table_row(model, g) for g in ["Metro", "Tier-2", "absolute gap"]]
    _, tfidf_f1, network_f1 = table_row(text, "macro-F1")
    refused = line_value(rag, "- In-scope questions wrongly refused:")

    results = [("B", champion + ", CV ROC AUC", cv_auc), ("B", champion + ", test ROC AUC", auc),
               ("B", f"{champion}, test precision / recall / F1 at 0.5", f"{precision} / {recall} / {f1}"),
               ("B", f"{champion}, test precision / recall / F1 at {threshold}", f"{cost[5]} / {cost[6]} / {cost[7]}"),
               ("B", f"Test cost at {threshold}", "INR " + cost[8]),
               ("C", "TF-IDF + logistic regression, macro-F1", tfidf_f1),
               ("C", "MiniLM + network, macro-F1", network_f1)]
    for method in ["section chunks", "fixed chunks", "keyword baseline"]:
        _, hit1, hit3 = table_row(rag, method)
        results.append(("D", method + ", hit@1 / hit@3", hit1 + " / " + hit3))
    results = pd.DataFrame(results, columns=["Part", "measure", "value"])

    refund_rate = orders["refund_requested"].mean() * 100
    delay = orders["actual_delivery_min"] - orders["promised_eta_min"]
    late_share = (delay >= 30).mean() * 100

    new = f"""## Results summary

{to_md(results)}
## Model card

- **Intended use:** show the care team which orders may lead to a refund request, so that they can check them early. It runs after delivery, because it needs the actual delivery time. It must not be used to reject a refund.
- **Data:** 4,000 synthetic orders and 900 synthetic tickets from a generator script. No real customer data is used.
- **Metrics:** at the threshold {threshold} the model finds {float(cost[6]):.0%} of the test refunds, and {float(cost[5]):.0%} of the orders that it flags are real refunds.
- **Fairness:** the model flags {float(metro[3]):.1%} of Metro and {float(tier2[3]):.1%} of Tier-2 orders (gap {gap[3]}). The recall gap is {gap[4]} and the precision gap is {gap[5]}. Tier-2 has only {tier2[2]} refunds in the test set, so these gaps are only indicative.
- **Known limitations:**
  - The model misses many refunds, so it cannot replace the care team.
  - The threshold was chosen on the test set, so the real cost may be higher.
  - Cleaning values and customer segments were calculated on all rows, including test rows.
  - The policy search wrongly refuses {refused} test questions. The mock LLM repeats only the best policy, so a wrong search gives a wrong answer.
  - Everything was tested on synthetic data only.
- **Human oversight:** a person must review every order that is flagged as high risk before any refund is rejected (policy P12). A person must also decide when a customer disputes an answer.

## Monitoring and retraining

| Signal | Value in this data | Trigger for retraining |
|---|---|---|
| Refund rate | {refund_rate:.1f}% of orders | above 14% or below 8% for two weeks in a row |
| Delivery delay | {late_share:.1f}% of orders are 30 or more minutes late | the share doubles, or the median delay changes by more than 5 minutes for a week |
| Ticket category mix | 16.7% for each category | one category goes above 30% of the tickets in a week |
| Model quality | test ROC AUC {auc} | ROC AUC falls by more than 0.05 on a month of new orders |

When policies.md changes, the policy store must be rebuilt with `python -m src.rag`. No model training is needed for that.

{open("docs/versioning_notes.md").read()}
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
"""
    
    readme = open("README.md").read().split("## Results summary")[0].rstrip()
    open("README.md", "w").write(readme + "\n\n" + new)
    print(new)
