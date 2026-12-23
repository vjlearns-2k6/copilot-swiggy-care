import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

import pandas as pd

from src.data import to_md
from src.predict import predict_batch, predict_one

COMMAND = "python -m uvicorn app:app --host 127.0.0.1 --port 8000"
URL = "http://127.0.0.1:8000"
ORDERS = "data/processed/orders_clean.csv"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))      # talk to this computer directly



def call(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(URL + path, data=data, headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    try:
        with opener.open(request) as response:
            status, text = response.status, response.read()
    except urllib.error.HTTPError as error:      
        status, text = error.code, error.read()
    return status, json.loads(text), (time.perf_counter() - start) * 1000


def wait_until_ready(server):
    for _ in range(180):
        if server.poll() is not None:
            raise RuntimeError("The server stopped. Run this to see why: " + COMMAND)
        try:
            return call("/health")
        except urllib.error.URLError:
            time.sleep(1)
    raise RuntimeError("The server did not start in time")


if __name__ == "__main__":
    orders = pd.read_csv(ORDERS).drop(columns="refund_requested")
    by_id = orders.set_index("order_id", drop=False)
    late = json.loads(by_id.loc["ORD000266"].to_json())
    on_time = json.loads(by_id.loc["ORD000002"].to_json())
    broken = {**on_time, "payment_mode": "Bitcoin", "items_count": 0}

    
    requests = [
        ("/predict-risk", "late order", late),
        ("/predict-risk", "order with a small delay", on_time),
        ("/predict-risk", "INVALID: unknown payment mode and zero items", broken),
        ("/triage", "late order", {"text": "my order has not arrived and it is late"}),
        ("/triage", "payment problem", {"text": "money got debited but the order was not confirmed"}),
        ("/triage", "INVALID: empty text", {"text": "   "}),
        ("/ask", "order question", {"message": "ORD000266 was very late, what do I get?", "session_id": "demo"}),
        ("/ask", "same session, no order ID", {"message": "Will I get any compensation for it?", "session_id": "demo"}),
        ("/ask", "policy question", {"message": "How long does a card refund take?", "session_id": "demo"}),
        ("/ask", "INVALID: no session_id", {"message": "Where is my order?"}),
    ]

    server = subprocess.Popen([sys.executable] + COMMAND.split()[1:],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        status, health, ms = wait_until_ready(server)
        log = "# API log\n\n## 1. Start the server\n\n    " + COMMAND + "\n\n"
        log += f"## 2. Requests and responses\n\n### GET /health\n\nStatus {status}, {ms:.1f} ms\n\n"
        log += "```json\n" + json.dumps(health) + "\n```\n"
        rows = []
        for path, name, body in requests:
            status, reply, ms = call(path, body)
            rows.append({"endpoint": path, "request": name, "status": status, "time (ms)": round(ms, 1)})
            log += (f"\n### POST {path} - {name}\n\nStatus {status}, {ms:.1f} ms\n\nRequest:\n\n```json\n"
                    + json.dumps(body, indent=2) + "\n```\n\nResponse:\n\n```json\n"
                    + json.dumps(reply, indent=2) + "\n```\n")
    finally:
        server.terminate()      
        server.wait()
    table = pd.DataFrame(rows)
    log += ("\n### All response times\n\nThe first call of an endpoint can be slower, "
            "because it loads its model.\n\n") + to_md(table)

    records = orders.head(100).to_dict("records")
    predict_one(records[0])     
    start = time.perf_counter()
    for record in records:
        predict_one(record)
    one_ms = (time.perf_counter() - start) * 1000 / 100
    start = time.perf_counter()
    result = predict_batch(ORDERS, "data/processed/batch_predictions.csv")
    batch_ms = (time.perf_counter() - start) * 1000
    speed = pd.DataFrame([
        {"mode": "predict_one", "orders": 100, "total (ms)": round(one_ms * 100, 1), "per order (ms)": round(one_ms, 4)},
        {"mode": "predict_batch", "orders": len(result), "total (ms)": round(batch_ms, 1),
         "per order (ms)": round(batch_ms / len(result), 4)}])
    log += "\n## 3. Batch against real-time\n\n" + to_md(speed.astype(object))
    log += "\n" + open("docs/api_notes.md").read()
    open("docs/api_log.md", "w").write(log)
    print(table.to_string())
    print(speed.to_string())
