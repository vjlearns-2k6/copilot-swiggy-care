import re

import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

from src.data import to_md
from src.llm import NO_ANSWER
from src.rag import (MIN_SCORE, answer, cosine_sim, fixed_chunks, load_store, make_store,
                     read_policies, retrieve, section_chunks)
from src.text import embed_texts

QUESTIONS = [
    ("My food reached after an hour, do I get anything for the wait?", "P01"),
    ("How long until the money is back in my bank account after cancelling?", "P02"),
    ("They forgot to include my raita", "P03"),
    ("The biryani was stone cold and soggy when it arrived", "P04"),
    ("Amount debited from my UPI but the order did not go through", "P05"),
    ("Can I pay by cash for a 3000 rupee order?", "P06"),
    ("I changed my mind right after placing the order, any charge?", "P07"),
    ("Can I use two coupons together?", "P08"),
    ("I got a new SIM and need to update my registered number", "P09"),
    ("The app freezes whenever I open the cart", "P10"),
    ("Do Gold members pay delivery fee on small orders?", "P11"),
    ("Nobody solved my issue for three days, who do I talk to?", "P12"),
]
OUT_OF_SCOPE = ["What is the capital of Australia?",
                "Recommend a good laptop under 60000 rupees",
                "How do I invest in mutual funds?"]



def keyword_search(query, chunks, k=3):
    words = set(re.findall(r"[a-z0-9]+", query.lower())) - ENGLISH_STOP_WORDS
    results = []
    for c in chunks:
        score = len(words & set(re.findall(r"[a-z0-9]+", c["text"].lower())))
        if score > 0:
            results.append({"id": c["id"], "score": score})
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:k]


if __name__ == "__main__":
    text = read_policies()
    sections, fixed = section_chunks(text), fixed_chunks(text)
    section_store, fixed_store = load_store(), make_store(fixed)
    report = "# Policy retrieval report\n\n## 1. Chunking\n\n"
    report += f"- Section chunker: {len(sections)} chunks\n- Fixed-size chunker (200 characters): {len(fixed)} chunks\n"


    cut = [c for c in fixed if c["start"] > 0 and text[c["start"] - 1].isalnum() and text[c["start"]].isalnum()]
    rows = []
    for c in cut[:3]:
        piece = " ".join(c["text"].split())
        rows.append({"chunk": c["id"], "text before the cut": "..." + " ".join(text[c["start"] - 20:c["start"]].split()),
                     "chunk starts with": piece[:40] + "...", "chunk ends with": "..." + piece[-40:]})
    report += "\nThree chunks that start in the middle of a word:\n\n" + to_md(pd.DataFrame(rows))


    question_vectors = embed_texts([q for q, _ in QUESTIONS]).astype(float)
    differences = []
    for q in question_vectors:
        for c in section_store:
            library = cosine_similarity([q], [c["vector"]])[0][0]
            differences.append(abs(cosine_sim(q, c["vector"]) - library))
    assert max(differences) < 1e-6
    report += (f"\n## 2. Cosine similarity\n\nChecked {len(differences)} vector pairs. "
               f"Largest difference from scikit-learn: {max(differences):.2e}\n")


    policies_of = {c["id"]: c["policies"] for c in sections + fixed}
    methods = {
        "section chunks": lambda q: retrieve(q, 3, section_store),
        "fixed chunks": lambda q: retrieve(q, 3, fixed_store),
        "keyword baseline": lambda q: keyword_search(q, sections, 3)}
    hits = {name: [0, 0] for name in methods}
    rows, first_is_right = [], []
    for number, (question, correct) in enumerate(QUESTIONS, start=1):
        row, right = {"#": number, "question": question, "correct": correct}, {}
        for name, search in methods.items():
            results = search(question)
            found = [correct in policies_of[r["id"]] for r in results]
            right[name] = bool(found) and found[0]
            hits[name][0] += right[name]
            hits[name][1] += any(found)
            top = results[0]["id"] if results else "nothing"
            if name == "fixed chunks":
                top += " (" + ", ".join(policies_of[top]) + ")"
            row[name + ": top 1"] = top + (" - right" if right[name] else " - wrong")
        rows.append(row)
        first_is_right.append(right)
    summary = pd.DataFrame([{"method": name, "hit@1": f"{a}/12 ({a / 12:.1%})", "hit@3": f"{b}/12 ({b / 12:.1%})"}
                            for name, (a, b) in hits.items()])
    report += "\n## 3. Retrieval results\n\n" + to_md(summary) + "\n" + to_md(pd.DataFrame(rows).astype(object))
    gap = [i + 1 for i, r in enumerate(first_is_right) if r["section chunks"] and not r["keyword baseline"]]
    failed = [i + 1 for i, r in enumerate(first_is_right) if not r["section chunks"]]
    failed_fixed = [i + 1 for i, r in enumerate(first_is_right) if not r["fixed chunks"]]
    report += (f"\n- Keyword fails but section retrieval works for questions: {gap or 'none'}\n"
               f"- Section retrieval fails for questions: {failed or 'none'}\n"
               f"- Fixed-chunk retrieval fails for questions: {failed_fixed or 'none'}\n")


    rows, in_scores, out_scores, correct_count, refused_in, refused_out = [], [], [], 0, 0, 0
    for question, correct in QUESTIONS + [(q, "refuse") for q in OUT_OF_SCOPE]:
        score, reply = retrieve(question, 1)[0]["score"], answer(question)
        refused = reply == NO_ANSWER
        if correct == "refuse":
            out_scores.append(score)
            refused_out += refused
        else:
            in_scores.append(score)
            refused_in += refused
            correct_count += reply.endswith("[" + correct + "]")
        rows.append({"question": question, "expected": correct, "top-1 score": round(score, 4),
                     "result": "refused" if refused else reply[-5:]})


    highest_out = max(out_scores)
    above = [s for s in in_scores if s > highest_out]
    suggested = round((highest_out + min(above)) / 2, 4) if above else round(highest_out + 0.01, 4)
    report += "\n## 4. Hallucination check\n\n" + to_md(pd.DataFrame(rows))
    report += (f"\n- Highest out-of-scope score: {highest_out:.4f}\n"
               f"- Next higher in-scope score: {min(above) if above else float('nan'):.4f}\n"
               f"- Suggested MIN_SCORE (halfway): {suggested}\n- MIN_SCORE used: {MIN_SCORE}\n"
               f"- In-scope questions answered with the correct policy: {correct_count} of 12\n"
               f"- In-scope questions wrongly refused: {refused_in} of 12\n"
               f"- Out-of-scope questions correctly refused: {refused_out} of 3\n"
               "- Limitation: MIN_SCORE was chosen from these same 15 questions, so new questions may behave differently.\n")

    report += "\n" + open("docs/rag_notes.md").read()
    open("docs/rag_report.md", "w").write(report)
    print(report)
