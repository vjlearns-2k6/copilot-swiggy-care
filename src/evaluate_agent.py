import json

import pandas as pd

from src.agent import run_agent
from src.data import to_md
from src.memory import Memory

SESSION = [
    "Hi, I am Aarav from Pune.",
    "My order ORD000266 was very late.",
    "Will I get any compensation for it?",
    "Also what is the refund timeline for UPI?",
    "Can I use two promo codes next time?",
    "How do I change my registered mobile number?",
    "Do Gold members get free delivery?",
    "The app freezes on the cart page.",
    "What is the cancellation fee after the restaurant accepts?",
    "Is Cash on Delivery allowed for a 2500 rupee order?",
    "Remind me which order I complained about and what is my name?",
    "What did I ask earlier about changing my number?",
]
# message, expected delay, expected INR
SCENARIOS = [
    ("ORD000266 was delivered so late, what do I get?", 104, 100),
    ("Order ORD000047 arrived late", 58, 50),
    ("ORD000009 reached after a long wait", 30, 50),
    ("ORD000001 was a bit late", 29, 0),
    ("ORD000002 was fine, just checking the status", 8, 0),
    ("ORD999999 never reached me", None, None),
    ("Where is ORD00026?", None, None),
    ("How long does a card refund take?", None, None),
]


def tool_names(result):
    return ", ".join(result["tools_called"]) or "none"


def check_scenario(number, result, delay, amount):
    if number <= 5:
        found = [t["observation"] for t in result["trace"] if t["action"] == "check_delay_compensation"]
        ok = bool(found) and found[0]["delay_min"] == delay and found[0]["compensation_inr"] == amount
        return ok, f"delay {found[0]['delay_min']}, INR {found[0]['compensation_inr']}, P01" if found else "no result"
    if number == 6:
        return result["tools_called"] == ["get_order_details"], "order not found"
    if number == 7:
        return result["tools_called"] == [], "malformed ID"
    return result["tools_called"] == ["search_policy"] and result["answer"].endswith("[P02]"), result["answer"][-5:]


if __name__ == "__main__":
    report = "# Agent report\n\n" + open("docs/agent_rules.md").read()

    
    report += "\n## 2. Invalid input\n\n"
    rows = []
    for name, message in [("malformed ID", "Where is ORD00026?"), ("empty message", "   "),
                          ("unknown ID", "ORD999999 never reached me")]:
        r = run_agent(message, Memory())
        rows.append({"case": name, "message": message, "tools called": tool_names(r), "answer": r["answer"]})
    report += to_md(pd.DataFrame(rows))

    report += "\n## 3. Conversation with 12 turns\n"
    memory = Memory()
    for number, message in enumerate(SESSION, start=1):
        r = run_agent(message, memory)
        recalled = "; ".join(f"turn {x['turn']} ({x['score']})" for x in r["recalled"]) or "none"
        report += (f"\n### Turn {number}\n\n- User: {message}\n- Answer: {r['answer']}\n"
                   f"- Thought: {r['trace'][0]['thought']}\n- Tools called: {tool_names(r)}\n"
                   f"- Buffer view: {r['buffer_tokens']} tokens\n"
                   f"- Older turns dropped from the view: {'yes, ' + str(r['turns_dropped']) + ' entries' if r['turns_dropped'] else 'no'}\n"
                   f"- Recalled turns (similarity): {recalled}\n")
        if number == 2:
            example = r["trace"]
    report += ("\nWhich memory part gave the answer:\n\n"
               "- Turn 3: key facts (last_order_id), because the message has no order ID.\n"
               "- Turn 11: key facts (name and last_order_id), because turns 1 and 2 are no longer in the view.\n"
               f"- Turn 12: vector memory, which recalled turn {r['recalled'][0]['turn']} "
               f"with similarity {r['recalled'][0]['score']}.\n")
    report += "\nFull trace of turn 2:\n\n```json\n" + json.dumps(example, indent=2) + "\n```\n"

    report += "\n## 4. Eight scenarios\n\n"
    rows = []
    for number, (message, delay, amount) in enumerate(SCENARIOS, start=1):
        r = run_agent(message, Memory())
        ok, result = check_scenario(number, r, delay, amount)
        rows.append({"#": number, "message": message, "tools called": tool_names(r), "result": result,
                     "matches expected": "yes" if ok else "NO", "answer": r["answer"]})
    report += to_md(pd.DataFrame(rows).astype(object))

    report += "\n" + open("docs/agent_notes.md").read()
    open("docs/agent_report.md", "w").write(report)
    print(report)
