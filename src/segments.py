import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from src.data import to_md

SEGMENT_COLUMNS = ["orders_last_90d", "avg_order_value_inr", "customer_tenure_days"]
BEST_K = 3      


def name_segments(profile):
    names = {}
    premium = profile["avg_order_value_inr"].idxmax()
    regular = profile["orders_last_90d"].drop(premium).idxmax()
    for segment in profile.index:
        if segment == premium:
            names[segment] = "Premium spenders"
        elif segment == regular:
            names[segment] = "Frequent regulars"
        else:
            names[segment] = "New or occasional"
    return names


if __name__ == "__main__":
    orders = pd.read_csv("data/processed/orders_features.csv")

    
    customers = orders[["customer_id"] + SEGMENT_COLUMNS].drop_duplicates("customer_id")
    customers = customers.reset_index(drop=True)
    print("Customers:", len(customers))

   
    scaler = StandardScaler()
    X = scaler.fit_transform(customers[SEGMENT_COLUMNS])

 
    rows = []
    for k in range(2, 7):
        model = KMeans(n_clusters=k, random_state=42, n_init=10).fit(X)
        rows.append({"K": k, "inertia": round(model.inertia_, 2),
                     "silhouette": round(silhouette_score(X, model.labels_), 4)})
    k_table = pd.DataFrame(rows).astype({"K": str})
    print(k_table)

    
    kmeans = KMeans(n_clusters=BEST_K, random_state=42, n_init=10).fit(X)
    customers["segment"] = kmeans.labels_
    orders = orders.merge(customers[["customer_id", "segment"]], on="customer_id", how="left")

    profile = customers.groupby("segment")[SEGMENT_COLUMNS].mean().round(2)
    profile.insert(0, "customers", customers["segment"].value_counts())
    profile["refund_rate_percent"] = (orders.groupby("segment")["refund_requested"].mean() * 100).round(2)
    names = name_segments(profile)
    profile.insert(0, "name", [names[s] for s in profile.index])
    profile.insert(0, "segment", profile.index)
    print(profile)

    
    orders.to_csv("data/processed/orders_model.csv", index=False)
    customers[["customer_id", "segment"]].to_csv("data/processed/customer_segments.csv", index=False)
    joblib.dump({"scaler": scaler, "kmeans": kmeans}, "models/segmenter.pkl")
    with open("docs/segment_tables.md", "w") as f:
        f.write("### Choosing K\n\n" + to_md(k_table) + "\n### Segment profiles\n\n" + to_md(profile))
