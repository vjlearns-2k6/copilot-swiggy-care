
SEGMENTS = [0, 1, 2]


DROP = ["order_id", "customer_id", "order_date", "city", "membership_level",
        "distance_band", "refund_requested"]


def make_model_input(df):
    X = df.drop(columns=[c for c in DROP if c in df.columns])

   
    for s in SEGMENTS:
        X["segment_" + str(s)] = (X["segment"] == s).astype(int)
    X = X.drop(columns="segment")

    
    return X[sorted(X.columns)].astype(float)
