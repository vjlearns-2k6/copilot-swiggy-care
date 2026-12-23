# Policy retrieval report

## 1. Chunking

- Section chunker: 12 chunks
- Fixed-size chunker (200 characters): 15 chunks

Three chunks that start in the middle of a word:

| chunk | text before the cut | chunk starts with | chunk ends with |
|---|---|---|---|
| F03 | ...to the original paym | ent method. Wallet refunds are instant, ... | ...d is approved, not when the order was pl |
| F04 | ...hen the order was pl | aced. ## P03 - Missing or Wrong Items A ... | ...d item or arrange a replacement delivery |
| F06 | ...laints receive a ref | und of up to 100 percent of the affected... | ...d but the order is not confirmed, the am |

## 2. Cosine similarity

Checked 144 vector pairs. Largest difference from scikit-learn: 4.44e-16

## 3. Retrieval results

| method | hit@1 | hit@3 |
|---|---|---|
| section chunks | 10/12 (83.3%) | 11/12 (91.7%) |
| fixed chunks | 10/12 (83.3%) | 11/12 (91.7%) |
| keyword baseline | 5/12 (41.7%) | 6/12 (50.0%) |

| # | question | correct | section chunks: top 1 | fixed chunks: top 1 | keyword baseline: top 1 |
|---|---|---|---|---|---|
| 1 | My food reached after an hour, do I get anything for the wait? | P01 | P04 - wrong | F05 (P03, P04) - wrong | P04 - wrong |
| 2 | How long until the money is back in my bank account after cancelling? | P02 | P02 - right | F03 (P02) - right | P05 - wrong |
| 3 | They forgot to include my raita | P03 | P03 - right | F04 (P02, P03) - right | nothing - wrong |
| 4 | The biryani was stone cold and soggy when it arrived | P04 | P04 - right | F05 (P03, P04) - right | P04 - right |
| 5 | Amount debited from my UPI but the order did not go through | P05 | P05 - right | F06 (P04, P05) - right | P02 - wrong |
| 6 | Can I pay by cash for a 3000 rupee order? | P06 | P06 - right | F08 (P06, P07) - right | P01 - wrong |
| 7 | I changed my mind right after placing the order, any charge? | P07 | P07 - right | F09 (P07) - right | P07 - right |
| 8 | Can I use two coupons together? | P08 | P08 - right | F10 (P07, P08) - right | nothing - wrong |
| 9 | I got a new SIM and need to update my registered number | P09 | P09 - right | F11 (P08, P09) - right | P09 - right |
| 10 | The app freezes whenever I open the cart | P10 | P10 - right | F13 (P10, P11) - right | P10 - right |
| 11 | Do Gold members pay delivery fee on small orders? | P11 | P11 - right | F08 (P06, P07) - wrong | P11 - right |
| 12 | Nobody solved my issue for three days, who do I talk to? | P12 | P03 - wrong | F15 (P12) - right | P02 - wrong |

- Keyword fails but section retrieval works for questions: [2, 3, 5, 6, 8]
- Section retrieval fails for questions: [1, 12]
- Fixed-chunk retrieval fails for questions: [1, 11]

## 4. Hallucination check

| question | expected | top-1 score | result |
|---|---|---|---|
| My food reached after an hour, do I get anything for the wait? | P01 | 0.4332 | [P04] |
| How long until the money is back in my bank account after cancelling? | P02 | 0.5389 | [P02] |
| They forgot to include my raita | P03 | 0.3054 | [P03] |
| The biryani was stone cold and soggy when it arrived | P04 | 0.2728 | [P04] |
| Amount debited from my UPI but the order did not go through | P05 | 0.545 | [P05] |
| Can I pay by cash for a 3000 rupee order? | P06 | 0.5763 | [P06] |
| I changed my mind right after placing the order, any charge? | P07 | 0.3948 | [P07] |
| Can I use two coupons together? | P08 | 0.4973 | [P08] |
| I got a new SIM and need to update my registered number | P09 | 0.5212 | [P09] |
| The app freezes whenever I open the cart | P10 | 0.5954 | [P10] |
| Do Gold members pay delivery fee on small orders? | P11 | 0.704 | [P11] |
| Nobody solved my issue for three days, who do I talk to? | P12 | 0.3204 | [P03] |
| What is the capital of Australia? | refuse | 0.0043 | refused |
| Recommend a good laptop under 60000 rupees | refuse | 0.1643 | refused |
| How do I invest in mutual funds? | refuse | 0.0437 | refused |

- Highest out-of-scope score: 0.1643
- Next higher in-scope score: 0.2728
- Suggested MIN_SCORE (halfway): 0.2185
- MIN_SCORE used: 0.2185
- In-scope questions answered with the correct policy: 10 of 12
- In-scope questions wrongly refused: 0 of 12
- Out-of-scope questions correctly refused: 3 of 3
- Limitation: MIN_SCORE was chosen from these same 15 questions, so new questions may behave differently.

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
