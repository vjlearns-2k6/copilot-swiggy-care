from data import read_orders, iqr_limits, to_md
import pandas as pd

df = read_orders().drop_duplicates()
main_columns = ["order_value_inr", "delivery_distance_km", "actual_delivery_min", "restaurant_rating"]


rows = []
for col in main_columns:
    low, high = iqr_limits(df[col])
    outliers = ((df[col] < low) | (df[col] > high)).sum()
    rows.append({"column": col, "min": df[col].min(), "Q1": df[col].quantile(0.25),
                 "median": df[col].median(), "Q3": df[col].quantile(0.75), "max": df[col].max(),
                 "skew": round(df[col].skew(), 3), "lower fence": round(low, 3),
                 "upper fence": round(high, 3), "outliers": outliers})
summary = pd.DataFrame(rows)

corr = df.corr(numeric_only=True)["refund_requested"].drop("refund_requested")
corr = corr.sort_values(key=abs, ascending=False).round(4)
corr_table = pd.DataFrame({"column": corr.index, "correlation": corr.values})

text = "# EDA findings\n\n## (a) and (b) Summary and outliers\n\n" + to_md(summary)
text += "\n## (c) Correlation with refund_requested\n\n" + to_md(corr_table)


text += "\n## (d) Refund rates\n"
for col in ["city_tier", "payment_mode", "weather"]:
    rate = (df.groupby(col)["refund_requested"].mean() * 100).round(2)
    table = pd.DataFrame({col: rate.index, "refund rate (%)": rate.values})
    text += "\n" + to_md(table)


with open("docs/eda_notes.md") as notes:
    text += "\n" + notes.read()
with open("docs/eda_findings.md", "w") as f:
    f.write(text)
print(text)
