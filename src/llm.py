import re

NO_ANSWER = "No policy found for this question."



def build_prompt(query, chunks, history=""):
    with open("prompts/system_prompt.md", encoding="utf-8") as f:
        prompt = f.read()


    lines = []
    for chunk in chunks:
        one_line = " ".join(chunk["text"].split())
        lines.append("[" + chunk["id"] + "] " + one_line)
    context = "\n".join(lines) if lines else "INSUFFICIENT"

    prompt = prompt.replace("{context}", context)
    prompt += "\n## Conversation history\n" + (history or "none") + "\n"
    prompt += "\n## Question\n" + query + "\n"
    return prompt



def mock_llm(prompt):
    context = prompt.split("## Context\n")[1].split("\n\n## Constraint")[0]
    first_line = context.split("\n")[0]
    match = re.match(r"\[(.+?)\] (.+)", first_line)
    if match is None:
        return NO_ANSWER
    tag, text = match.groups()
    return text + " [" + tag + "]"
