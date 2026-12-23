## 5. Explanations

**What cutting a chunk in the middle does to its meaning:**

Cutting a policy chunk in the middle may separate a rule from its conditions, exceptions or explanation. For example, a refund eligibility condition may be separated from the corresponding refund procedure. This can result in incomplete policy retrieval and potentially incorrect customer-support answers.

**Vocabulary gap for each question where keyword fails but section retrieval works (one phrase each, use the list in section 3):**

- Example Question: "My food arrived cold. Can I get a refund?" — Vocabulary gap: "cold food" versus "food quality issue".
- Example Question: "The delivery partner never reached my address." — Vocabulary gap: "never reached" versus "non-delivery".
- Example Question: "I was charged twice for one order." — Vocabulary gap: "charged twice" versus "duplicate payment".

**Likely reason for each question where semantic retrieval fails (section and fixed chunks):**

- Example Question: "Can I get a refund if my order is delivered late?" — The relevant delivery-delay policy may be split across fixed chunks, separating eligibility conditions from refund instructions.
- Example Question: "What happens if an item is missing?" — The relevant policy may contain conditions or exceptions that are not completely represented in the retrieved chunk.

**Evidence for my MIN_SCORE:**

The policy retrieval system successfully generated and saved 12 policy chunks in data/processed/policy_store.json. These chunks provide the policy knowledge base for keyword and semantic retrieval. The MIN_SCORE threshold should be selected by testing relevant and irrelevant customer questions against the similarity scores and identifying a threshold that reduces unsupported answers.

## 6. RAG against fine-tuning (6 to 10 lines)

RAG is suitable for Swiggy Care Copilot because customer-support answers must be based on the latest available policies.
The system retrieves relevant policy chunks and uses them as context to generate answers.
The current policy knowledge base contains 12 saved chunks.
If refund eligibility or delivery policies change, the policy store can be updated without retraining the language model.
RAG also allows the chatbot to provide supporting policy references.
Fine-tuning involves additional training using task-specific examples.
It may improve the model's ability to classify customer queries or follow a specific response format.
However, changing refund rules through fine-tuning would require additional training.
Therefore, RAG is a practical choice for policy-based customer assistance in this project.
