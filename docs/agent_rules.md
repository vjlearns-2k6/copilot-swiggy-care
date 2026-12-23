## 1. How the agent decides

The agent works in four stages: Perceive, Reason, Act, Observe. It uses the first rule that fits.

| # | Message | Tools called | Answer comes from |
|---|---|---|---|
| 1 | Empty or only spaces | none | polite request for a question |
| 2 | Contains a malformed order ID | none | polite refusal |
| 3 | No order ID, asks "what did I ask" or "did I say" | none | vector memory |
| 4 | No order ID, asks for a saved fact (name, which order, "remind me") | none | key facts |
| 5 | Has a valid order ID, or is about lateness or compensation while an order is remembered | get_order_details, check_delay_compensation, predict_refund_risk | delay result (policy P01) |
| 6 | Same as rule 5, and also asks a policy question ("?" with a word like refund, cancel or promo) | the three tools above and search_policy | delay result if it is about lateness, otherwise the policy |
| 7 | Greeting or introduction without a question | none | greeting |
| 8 | Everything else | search_policy | best policy, or a refusal if its score is below MIN_SCORE |

- If the order is not found, the agent stops after get_order_details and refuses politely.
- The ticket category is saved in the result and named in the thought. It never stops the order tools in rule 5.
- The refund risk stays in the trace for the care team. The customer does not see it.
