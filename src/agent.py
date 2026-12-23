import re

from src import rag, tools
from src.llm import build_prompt, mock_llm
from src.memory import count_tokens, view_to_text
from src.text import classify_ticket


LATE_WORDS = r"\blate\b|\bdelay|compensat|long wait|(not|never) (yet )?(arrived|reached)"
RECALL_WORDS = r"did i (ask|say|tell)|i asked"
FACT_WORDS = r"what is my name|my name\?|which order|remind me|where am i from"
GREETING_WORDS = r"^(hi|hello|hey)\b|\bi am [A-Z]|\bmy name is\b"
POLICY_WORDS = (r"refund|cancel|promo|coupon|discount|cash|gold|member|mobile|account|\bapp\b|"
                r"payment|\bupi\b|\bcard\b|missing|wrong|cold|stale|spilled|escalat")

TOOLS = {"get_order_details": tools.get_order_details,
         "check_delay_compensation": tools.check_delay_compensation,
         "predict_refund_risk": tools.predict_refund_risk,
         "search_policy": tools.search_policy}


def has(pattern, text):
    return re.search(pattern, text, flags=re.I) is not None



def perceive(message):
    
    ids = [i.upper() for i in re.findall(r"\bORD[-_#]?\w*\d\w*", message, flags=re.I)]
    bad = [i for i in ids if not re.fullmatch(r"ORD\d{6}", i)]
    if message.strip():
        category, confidence = classify_ticket(message)
    else:
        category, confidence = None, 0.0
    return {"text": message, "order_id": ids[0] if ids and not bad else None,
            "bad_id": bad[0] if bad else None, "category": category, "confidence": round(confidence, 4)}



def reason(seen, memory):
    text = seen["text"]
    if not text.strip():
        return "The message is empty, so I ask for a question.", [], "empty"
    if seen["bad_id"]:
        return "The ID " + seen["bad_id"] + " is malformed, so I call no tool.", [], "bad_id"

    about_delay = has(LATE_WORDS, text)
    order_id = seen["order_id"]
    if order_id is None:
        if has(RECALL_WORDS, text):
            return "The customer asks about an earlier message, so I search my memory.", [], "recall"
        if has(FACT_WORDS, text):
            return "The customer asks about saved facts, so I read the key facts.", [], "facts"
        if about_delay:
            order_id = memory.facts.get("last_order_id")

    if order_id:
        plan = [("get_order_details", order_id), ("check_delay_compensation", order_id),
                ("predict_refund_risk", order_id)]
        thought = "I have order " + order_id + ", so I check its details, delay credit and refund risk."
        source = "order"
        if "?" in text and has(POLICY_WORDS, text):
            plan.append(("search_policy", text))
            thought += " There is also a policy question."
            if not about_delay:
                source = "policy"
        return thought, plan, source

    if "?" not in text and has(GREETING_WORDS, text) and not has(POLICY_WORDS, text):
        return "The customer says hello, so I save the facts and greet them.", [], "greeting"
    thought = "No order is needed. The topic is " + seen["category"] + ", so I search the policies."
    return thought, [("search_policy", text)], "policy"


def act(thought, plan):
    trace, results = [], {}
    for name, value in plan:
        observation = TOOLS[name](value)
        results[name] = observation
        trace.append({"thought": thought, "action": name, "action_input": value, "observation": observation})
        
        if "error" in observation:
            break
    return trace, results



def make_context(results, source, memory, recalled):
    if source == "recall":
        if not recalled:
            return [{"id": "MEMORY", "text": "This is our first message, so there is nothing to recall."}]
        best = recalled[0]
        return [{"id": "MEMORY", "text": f"In turn {best['turn']} you asked: \"{best['text']}\""}]
    if source == "facts":
        return [{"id": "MEMORY", "text": memory.facts_text()}]
    if source == "greeting":
        name = memory.facts.get("name", "there")
        return [{"id": "MEMORY", "text": "Hello " + name + "! How can I help you with your order today?"}]

    order_chunks, policy_chunks = [], []
    if "check_delay_compensation" in results:
        r = results["check_delay_compensation"]
        delay, amount = r["delay_min"], r["compensation_inr"]
        text = f"Order {r['order_id']} has a delay of {delay} minutes against the promised time. "
        if delay <= 0:
            text = f"Order {r['order_id']} was not late (delay of {delay} minutes). "
        if amount > 0:
            text += f"You get a wallet credit of INR {amount}. It is added automatically within 24 hours."
        else:
            text += "Credit starts at a delay of 30 minutes, so the amount is INR 0."
        order_chunks.append({"id": r["policy_id"], "text": text})
        order_chunks.append({"id": "ORDER", "text": str(results["get_order_details"])})
        order_chunks.append({"id": "RISK", "text": str(results["predict_refund_risk"])})
    if "search_policy" in results:
        found = results["search_policy"]["results"]
        if found[0]["score"] >= rag.MIN_SCORE:      # same limit as in Part D
            policy_chunks = found
    return policy_chunks + order_chunks if source == "policy" else order_chunks + policy_chunks


def run_agent(message, session):
    """Answer one message. session is the Memory of this conversation."""
    seen = perceive(message)
    thought, plan, source = reason(seen, session)

    
    topic = message
    if source == "recall" and " about " in message:
        topic = message.split(" about ", 1)[1]
    recalled = session.recall(topic) if message.strip() else []
    session.update_facts(message, seen["order_id"])
    trace, results = act(thought, plan)

    if source == "empty":
        answer = "Sorry, I did not get any message. Please type your question and I will help."
    elif source == "bad_id":
        answer = ("Sorry, " + seen["bad_id"] + " is not a valid order ID. "
                  "Please send ORD followed by six digits, for example ORD000123.")
    elif "error" in results.get("get_order_details", {}):
        answer = "Sorry, I could not find order " + seen["order_id"] + ". Please check the order ID and try again."
    else:
        history = "Key facts: " + session.facts_text() + "\nRecalled turns:"
        for r in recalled:
            history += f"\n- turn {r['turn']}: {r['text']}"
        history += "\nRecent turns:\n" + view_to_text(session.history_for_prompt())
        answer = mock_llm(build_prompt(message, make_context(results, source, session, recalled), history))

    if not trace:      
        trace.append({"thought": thought, "action": "none", "action_input": message, "observation": source})
    if message.strip():
        session.add_turn(message, answer)

    view = session.history_for_prompt()
    return {"answer": answer, "trace": trace, "category": seen["category"], "answer_source": source,
            "tools_called": [t["action"] for t in trace if t["action"] != "none"],
            "recalled": recalled, "buffer_tokens": count_tokens(view),
            "turns_dropped": len(session.buffer) - len(view)}
