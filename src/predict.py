import joblib
import pandas as pd

from src.features import build_features
from src.model_input import make_model_input
from src.segments import SEGMENT_COLUMNS


RISK_THRESHOLD = 0.2


loaded = {}


def load_file(path, reader):
    if path not in loaded:
        loaded[path] = reader(path)
    return loaded[path]


def load_model(version="v2"):
    if version not in ["v1", "v2"]:
        raise ValueError("version must be v1 or v2")
    return load_file("models/model_" + version + ".pkl", joblib.load)



def add_segment(df):
    table = load_file("data/processed/customer_segments.csv", pd.read_csv)
    df = df.copy()
    df["segment"] = df["customer_id"].map(table.set_index("customer_id")["segment"])

    
    new = df["segment"].isna()
    if new.any():
        saved = load_file("models/segmenter.pkl", joblib.load)
        X = saved["scaler"].transform(df.loc[new, SEGMENT_COLUMNS])
        df.loc[new, "segment"] = saved["kmeans"].predict(X)
    df["segment"] = df["segment"].astype(int)
    return df



def predict_table(df, version="v2"):
    X = make_model_input(add_segment(build_features(df)))
    return load_model(version).predict_proba(X)[:, 1]


def predict_one(order_dict):
    return float(predict_table(pd.DataFrame([order_dict]))[0])


def predict_batch(input_csv, output_csv):
    orders = pd.read_csv(input_csv)
    result = orders[["order_id"]].copy()
    result["refund_risk"] = predict_table(orders)
    result["high_risk"] = result["refund_risk"] >= RISK_THRESHOLD
    result.to_csv(output_csv, index=False)
    return result
