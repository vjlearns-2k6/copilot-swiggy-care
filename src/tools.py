import re

import pandas as pd

from src.predict import RISK_THRESHOLD, predict_one
from src.rag import retrieve

loaded = {}



def find_order(order_id):
    if not re.fullmatch(r"ORD\d{6}", str(order_id)):
        return None, "Malformed order ID. It must be ORD followed by six digits."
    if "orders" not in loaded:
        loaded["orders"] = pd.read_csv("data/processed/orders_clean.csv").set_index("order_id", drop=False)
    orders = loaded["orders"]
    if order_id not in orders.index:
        return None, "Order " + order_id + " was not found."
    return orders.loc[order_id].to_dict(), None


def get_order_details(order_id):
    """Look up one order. Returns its details, or {"error": ...}."""
    order, error = find_order(order_id)
    if error:
        return {"error": error}
    return {"order_id": order_id,
            "city": order["city"],
            "payment_mode": order["payment_mode"],
            "promised_eta_min": int(order["promised_eta_min"]),
            "actual_delivery_min": int(order["actual_delivery_min"]),
            "delay_min": int(order["actual_delivery_min"] - order["promised_eta_min"]),
            "order_value_inr": int(order["order_value_inr"]),
            "membership_level": order["membership_level"]}


def check_delay_compensation(order_id):
    """Apply policy P01. Returns the delay, the credit in INR and the policy ID."""
    details = get_order_details(order_id)
    if "error" in details:
        return details
    delay = details["delay_min"]
    
    if delay >= 60:
        amount = 100
    elif delay >= 30:
        amount = 50
    else:
        amount = 0
    return {"order_id": order_id, "delay_min": delay, "compensation_inr": amount, "policy_id": "P01"}


def predict_refund_risk(order_id):
    """Use model v2. Returns the refund risk and if it reaches RISK_THRESHOLD."""
    order, error = find_order(order_id)
    if error:
        return {"error": error}
    order.pop("refund_requested")      
    risk = predict_one(order)
    return {"order_id": order_id, "refund_risk": round(risk, 4), "high_risk": risk >= RISK_THRESHOLD}


def search_policy(query):
    """Search the policy handbook. Returns the three best policies."""
    return {"query": query, "results": retrieve(query, k=3)}
