import json
import re

import numpy as np

from src.llm import build_prompt, mock_llm
from src.text import embed_texts

POLICY_FILE = "data/raw/policies.md"
STORE_FILE = "data/processed/policy_store.json"


MIN_SCORE = 0.2185

loaded = {}


def read_policies(path=POLICY_FILE):
    with open(path, encoding="utf-8") as f:
        return f.read()



def section_chunks(text):
    starts = [m.start() for m in re.finditer(r"^## P\d+", text, flags=re.M)]
    ends = starts[1:] + [len(text)]
    chunks = []
    for start, end in zip(starts, ends):
        title, body = text[start:end].strip().split("\n", 1)
        policy_id, name = title.replace("## ", "").split(" - ", 1)
        chunks.append({"id": policy_id, "text": name + ". " + body.strip(),
                       "start": start, "end": end, "policies": [policy_id]})
    return chunks



def fixed_chunks(text, size=200):
    sections = section_chunks(text)
    chunks = []
    for start in range(0, len(text), size):
        end = min(start + size, len(text))

        touched = [s["id"] for s in sections if start < s["end"] and end > s["start"]]
        chunks.append({"id": f"F{len(chunks) + 1:02d}", "text": text[start:end],
                       "start": start, "end": end, "policies": touched})
    return chunks



def cosine_sim(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    size = np.sqrt((a * a).sum()) * np.sqrt((b * b).sum())
    if size == 0:
        return 0.0
    return float((a * b).sum() / size)



def make_store(chunks):
    vectors = embed_texts([c["text"] for c in chunks])
    assert vectors.shape[1] == 384
    return [{**c, "vector": v.tolist()} for c, v in zip(chunks, vectors)]


def load_store():
    if "store" not in loaded:
        with open(STORE_FILE, encoding="utf-8") as f:
            loaded["store"] = json.load(f)
    return loaded["store"]



def retrieve(query, k=3, store=None):
    if store is None:
        store = load_store()
    query_vector = embed_texts([query])[0]
    results = [{"id": c["id"], "text": c["text"], "score": cosine_sim(query_vector, c["vector"])}
               for c in store]
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:k]



def answer(query):
    chunks = retrieve(query)
    if chunks[0]["score"] < MIN_SCORE:
        chunks = []
    return mock_llm(build_prompt(query, chunks, ""))


if __name__ == "__main__":
    store = make_store(section_chunks(read_policies()))
    with open(STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(store, f)
    print("Saved", len(store), "policy chunks to", STORE_FILE)
