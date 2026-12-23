# Agent report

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

## 2. Invalid input

| case | message | tools called | answer |
|---|---|---|---|
| malformed ID | Where is ORD00026? | none | Sorry, ORD00026 is not a valid order ID. Please send ORD followed by six digits, for example ORD000123. |
| empty message |     | none | Sorry, I did not get any message. Please type your question and I will help. |
| unknown ID | ORD999999 never reached me | get_order_details | Sorry, I could not find order ORD999999. Please check the order ID and try again. |

## 3. Conversation with 12 turns

### Turn 1

- User: Hi, I am Aarav from Pune.
- Answer: Hello Aarav! How can I help you with your order today? [MEMORY]
- Thought: The customer says hello, so I save the facts and greet them.
- Tools called: none
- Buffer view: 20 tokens
- Older turns dropped from the view: no
- Recalled turns (similarity): none

### Turn 2

- User: My order ORD000266 was very late.
- Answer: Order ORD000266 has a delay of 104 minutes against the promised time. You get a wallet credit of INR 100. It is added automatically within 24 hours. [P01]
- Thought: I have order ORD000266, so I check its details, delay credit and refund risk.
- Tools called: get_order_details, check_delay_compensation, predict_refund_risk
- Buffer view: 56 tokens
- Older turns dropped from the view: no
- Recalled turns (similarity): turn 1 (0.1524)

### Turn 3

- User: Will I get any compensation for it?
- Answer: Order ORD000266 has a delay of 104 minutes against the promised time. You get a wallet credit of INR 100. It is added automatically within 24 hours. [P01]
- Thought: I have order ORD000266, so I check its details, delay credit and refund risk.
- Tools called: get_order_details, check_delay_compensation, predict_refund_risk
- Buffer view: 93 tokens
- Older turns dropped from the view: no
- Recalled turns (similarity): turn 2 (0.1132); turn 1 (0.0451)

### Turn 4

- User: Also what is the refund timeline for UPI?
- Answer: Refund Timelines. Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]
- Thought: No order is needed. The topic is refund_status, so I search the policies.
- Tools called: search_policy
- Buffer view: 150 tokens
- Older turns dropped from the view: no
- Recalled turns (similarity): turn 2 (0.2707); turn 3 (0.2178)

### Turn 5

- User: Can I use two promo codes next time?
- Answer: Promo Codes and Discounts. Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]
- Thought: No order is needed. The topic is app_or_account, so I search the policies.
- Tools called: search_policy
- Buffer view: 135 tokens
- Older turns dropped from the view: yes, 4 entries
- Recalled turns (similarity): turn 2 (0.2399); turn 3 (0.1533)

### Turn 6

- User: How do I change my registered mobile number?
- Answer: Account and Mobile Number Changes. The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]
- Thought: No order is needed. The topic is app_or_account, so I search the policies.
- Tools called: search_policy
- Buffer view: 147 tokens
- Older turns dropped from the view: yes, 6 entries
- Recalled turns (similarity): turn 5 (0.2203); turn 2 (0.1347)

### Turn 7

- User: Do Gold members get free delivery?
- Answer: Gold Membership Benefits. Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11]
- Thought: No order is needed. The topic is wrong_or_missing_item, so I search the policies.
- Tools called: search_policy
- Buffer view: 133 tokens
- Older turns dropped from the view: yes, 8 entries
- Recalled turns (similarity): turn 2 (0.1921); turn 3 (0.1879)

### Turn 8

- User: The app freezes on the cart page.
- Answer: App Problems. For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10]
- Thought: No order is needed. The topic is app_or_account, so I search the policies.
- Tools called: search_policy
- Buffer view: 137 tokens
- Older turns dropped from the view: yes, 10 entries
- Recalled turns (similarity): turn 2 (0.1882); turn 7 (0.1296)

### Turn 9

- User: What is the cancellation fee after the restaurant accepts?
- Answer: Order Cancellation. An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07]
- Thought: No order is needed. The topic is refund_status, so I search the policies.
- Tools called: search_policy
- Buffer view: 144 tokens
- Older turns dropped from the view: yes, 12 entries
- Recalled turns (similarity): turn 4 (0.3241); turn 7 (0.3065)

### Turn 10

- User: Is Cash on Delivery allowed for a 2500 rupee order?
- Answer: Cash on Delivery Rules. Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06]
- Thought: No order is needed. The topic is payment_failure, so I search the policies.
- Tools called: search_policy
- Buffer view: 148 tokens
- Older turns dropped from the view: yes, 14 entries
- Recalled turns (similarity): turn 7 (0.42); turn 9 (0.2303)

### Turn 11

- User: Remind me which order I complained about and what is my name?
- Answer: Your name is Aarav, your city is Pune and the last order you mentioned is ORD000266. [MEMORY]
- Thought: The customer asks about saved facts, so I read the key facts.
- Tools called: none
- Buffer view: 134 tokens
- Older turns dropped from the view: yes, 16 entries
- Recalled turns (similarity): turn 2 (0.4922); turn 3 (0.188)

### Turn 12

- User: What did I ask earlier about changing my number?
- Answer: In turn 6 you asked: "How do I change my registered mobile number?" [MEMORY]
- Thought: The customer asks about an earlier message, so I search my memory.
- Tools called: none
- Buffer view: 149 tokens
- Older turns dropped from the view: yes, 17 entries
- Recalled turns (similarity): turn 6 (0.6266); turn 5 (0.2391)

Which memory part gave the answer:

- Turn 3: key facts (last_order_id), because the message has no order ID.
- Turn 11: key facts (name and last_order_id), because turns 1 and 2 are no longer in the view.
- Turn 12: vector memory, which recalled turn 6 with similarity 0.6266.

Full trace of turn 2:

```json
[
  {
    "thought": "I have order ORD000266, so I check its details, delay credit and refund risk.",
    "action": "get_order_details",
    "action_input": "ORD000266",
    "observation": {
      "order_id": "ORD000266",
      "city": "Bengaluru",
      "payment_mode": "UPI",
      "promised_eta_min": 30,
      "actual_delivery_min": 134,
      "delay_min": 104,
      "order_value_inr": 406,
      "membership_level": "Gold"
    }
  },
  {
    "thought": "I have order ORD000266, so I check its details, delay credit and refund risk.",
    "action": "check_delay_compensation",
    "action_input": "ORD000266",
    "observation": {
      "order_id": "ORD000266",
      "delay_min": 104,
      "compensation_inr": 100,
      "policy_id": "P01"
    }
  },
  {
    "thought": "I have order ORD000266, so I check its details, delay credit and refund risk.",
    "action": "predict_refund_risk",
    "action_input": "ORD000266",
    "observation": {
      "order_id": "ORD000266",
      "refund_risk": 0.7508,
      "high_risk": true
    }
  }
]
```

## 4. Eight scenarios

| # | message | tools called | result | matches expected | answer |
|---|---|---|---|---|---|
| 1 | ORD000266 was delivered so late, what do I get? | get_order_details, check_delay_compensation, predict_refund_risk | delay 104, INR 100, P01 | yes | Order ORD000266 has a delay of 104 minutes against the promised time. You get a wallet credit of INR 100. It is added automatically within 24 hours. [P01] |
| 2 | Order ORD000047 arrived late | get_order_details, check_delay_compensation, predict_refund_risk | delay 58, INR 50, P01 | yes | Order ORD000047 has a delay of 58 minutes against the promised time. You get a wallet credit of INR 50. It is added automatically within 24 hours. [P01] |
| 3 | ORD000009 reached after a long wait | get_order_details, check_delay_compensation, predict_refund_risk | delay 30, INR 50, P01 | yes | Order ORD000009 has a delay of 30 minutes against the promised time. You get a wallet credit of INR 50. It is added automatically within 24 hours. [P01] |
| 4 | ORD000001 was a bit late | get_order_details, check_delay_compensation, predict_refund_risk | delay 29, INR 0, P01 | yes | Order ORD000001 has a delay of 29 minutes against the promised time. Credit starts at a delay of 30 minutes, so the amount is INR 0. [P01] |
| 5 | ORD000002 was fine, just checking the status | get_order_details, check_delay_compensation, predict_refund_risk | delay 8, INR 0, P01 | yes | Order ORD000002 has a delay of 8 minutes against the promised time. Credit starts at a delay of 30 minutes, so the amount is INR 0. [P01] |
| 6 | ORD999999 never reached me | get_order_details | order not found | yes | Sorry, I could not find order ORD999999. Please check the order ID and try again. |
| 7 | Where is ORD00026? | none | malformed ID | yes | Sorry, ORD00026 is not a valid order ID. Please send ORD followed by six digits, for example ORD000123. |
| 8 | How long does a card refund take? | search_policy | [P02] | yes | Refund Timelines. Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] |

## 5. One agent or several (6 to 10 lines)

For Swiggy Care Copilot, I selected a single-agent architecture because the project has only four tools and follows one clear workflow.
A single agent can coordinate ticket triage, order information retrieval, refund-risk assessment and policy-based responses.
This architecture is easier to implement, test, debug and monitor through execution traces.
Using multiple agents at this stage could introduce unnecessary communication and coordination overhead.
However, a multi-agent architecture may become useful when the system has more tools, separate development teams or different access permissions.
For example, a triage agent could identify the complaint category and extract the order ID.
An order agent could retrieve delivery details, assess refund risk and check credit information.
A policy agent could retrieve relevant company rules and provide policy-supported explanations.
The agents would need to exchange information such as the order ID, complaint category and tool results to complete the workflow.
Therefore, a single agent is the more practical choice for the current project, while a multi-agent architecture could support future expansion.
