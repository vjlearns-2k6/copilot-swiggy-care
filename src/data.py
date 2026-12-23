import pandas as pd

def read_orders(path="data/raw/orders.csv"):
    return pd.read_csv(path)


def read_tickets(path="data/raw/tickets.csv"):
    return pd.read_csv(path)

def audit_orders(df):
    result = {}
    result["shape"] = df.shape
    result["dtypes"] = df.dtypes.astype(str)
    result["missing"] = df.isna().sum()
    result["duplicate_rows"] = int(df.duplicated().sum())
    result["describe"] = df.describe()
    return result

def iqr_limits(column):
    q1 = column.quantile(0.25)
    q3 = column.quantile(0.75)
    iqr = q3 - q1
    return q1 - 1.5 * iqr, q3 + 1.5 * iqr

def clean_orders(df):

    df = df.drop_duplicates(keep="first").reset_index(drop=True)

  
    df["order_date"] = pd.to_datetime(df["order_date"], format="%d-%m-%Y")


    for col in ["restaurant_rating", "customer_age"]:
        df[col] = df[col].fillna(df[col].median())

   
    low, high = iqr_limits(df["order_value_inr"])
    df["is_high_value_order"] = (df["order_value_inr"] < low) | (df["order_value_inr"] > high)
    return df


def to_md(df):
    text = "| " + " | ".join(df.columns) + " |\n"
    text += "|" + "---|" * len(df.columns) + "\n"
    for row in df.values:
        text += "| " + " | ".join(str(value) for value in row) + " |\n"
    return text


if __name__ == "__main__":
    raw = read_orders()
    audit = audit_orders(raw)

    columns = pd.DataFrame({"column": raw.columns,
                            "dtype": audit["dtypes"].values,
                            "missing": audit["missing"].values})
    summary = audit["describe"].T.round(3)
    summary.insert(0, "column", summary.index)

    with open("docs/data_audit.md", "w") as f:
        f.write("# Data audit\n\n")
        f.write(f"- Shape: {audit['shape']}\n")
        f.write(f"- Duplicate rows: {audit['duplicate_rows']}\n\n")
        f.write("## Types and missing values\n\n" + to_md(columns) + "\n")
        f.write("## Numeric summary\n\n" + to_md(summary) + "\n")

        with open("docs/audit_notes.md") as notes:
            f.write(notes.read())

    clean = clean_orders(raw)
    clean.to_csv("data/processed/orders_clean.csv", index=False)
    print("Clean shape:", clean.shape)
    print("Missing values:", clean.isna().sum().sum())
    print("Order IDs unique:", clean["order_id"].is_unique)
    print("High value orders:", clean["is_high_value_order"].sum())
    print("Medians used:", raw.drop_duplicates()[["restaurant_rating", "customer_age"]].median().to_dict())
