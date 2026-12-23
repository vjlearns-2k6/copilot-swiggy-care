import pandas as pd

LEVEL_CODES = {"Basic": 0, "Silver": 1, "Gold": 2}

BAND_EDGES = [0, 2, 4, 7, 15]
BAND_LABELS = ["very_near", "near", "medium", "far"]

CATEGORIES = {
    "city_tier": ["Metro", "Tier-2"],
    "cuisine_category": ["Biryani", "Chinese", "Desserts", "Fast Food", "North Indian", "South Indian"],
    "payment_mode": ["Card", "Cash on Delivery", "UPI", "Wallet"],
    "weather": ["Clear", "Rain"],
}


def build_features(df):
    
    df = df.copy()

    
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = df["order_date"].dt.month
    df["order_dayofweek"] = df["order_date"].dt.dayofweek      
    df["is_weekend"] = (df["order_dayofweek"] >= 5).astype(int)

    
    df["delay_min"] = df["actual_delivery_min"] - df["promised_eta_min"]
    df["delay_ratio"] = df["delay_min"] / df["promised_eta_min"]
    df["value_per_item"] = df["order_value_inr"] / df["items_count"]

   
    df["distance_band"] = pd.cut(df["delivery_distance_km"], bins=BAND_EDGES, labels=BAND_LABELS)


    df["membership_level_code"] = df["membership_level"].map(LEVEL_CODES)

   
    for col, values in CATEGORIES.items():
        for value in values:
            df[col + "_" + value] = (df[col] == value).astype(int)
    df = df.drop(columns=list(CATEGORIES))
    return df


if __name__ == "__main__":
    orders = pd.read_csv("data/processed/orders_clean.csv")
    features = build_features(orders)
    features.to_csv("data/processed/orders_features.csv", index=False)
    print("Feature shape:", features.shape)
    print("Missing values:", features.isna().sum().sum())
    print(features["distance_band"].value_counts())
