import re

from src.rag import cosine_sim
from src.text import embed_texts

MAX_CONTEXT_TOKENS = 150      


class Memory:
    """Remembers one conversation in three different ways."""

    def __init__(self):
        self.buffer = []       
        self.facts = {}        
        self.vectors = []      

    
    def update_facts(self, message, order_id=None):
        
        name = re.search(r"\b(?:I am|i am|I'm|[Mm]y name is) ([A-Z][a-z]+)", message)
        city = re.search(r"\bfrom ([A-Z][a-z]+)", message)
        if name:
            self.facts["name"] = name.group(1)
        if city:
            self.facts["city"] = city.group(1)
        if order_id:
            self.facts["last_order_id"] = order_id


    def facts_text(self):
        return ("Your name is " + self.facts.get("name", "not shared yet")
                + ", your city is " + self.facts.get("city", "not shared yet")
                + " and the last order you mentioned is " + self.facts.get("last_order_id", "not shared yet") + ".")

    def add_turn(self, message, answer):
        self.buffer.append({"role": "user", "text": message})
        self.buffer.append({"role": "AI", "text": answer})
        self.vectors.append({"turn": len(self.vectors) + 1, "text": message,
                             "vector": embed_texts([message])[0]})

    
    def history_for_prompt(self):
        view, tokens = [], 0
        for turn in reversed(self.buffer):
            size = len((turn["role"] + ": " + turn["text"]).split())
            if tokens + size > MAX_CONTEXT_TOKENS:
                break
            view.insert(0, turn)
            tokens += size
        return view

    
    def recall(self, query, k=2):
        if not self.vectors:
            return []
        query_vector = embed_texts([query])[0]
        results = [{"turn": v["turn"], "text": v["text"], "score": round(cosine_sim(query_vector, v["vector"]), 4)}
                   for v in self.vectors]
        results.sort(key=lambda r: r["score"], reverse=True)
        return results[:k]



def view_to_text(view):
    return "\n".join(turn["role"] + ": " + turn["text"] for turn in view)


def count_tokens(view):
    return len(view_to_text(view).split())
