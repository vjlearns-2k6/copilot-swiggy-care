# API log

## 1. Start the server

    python -m uvicorn app:app --host 127.0.0.1 --port 8000

## 2. Requests and responses

### GET /health

Status 200, 32.0 ms

```json
{"status": "ok", "model_version": "v2"}
```

### POST /predict-risk - late order

Status 200, 118.5 ms

Request:

```json
{
  "order_id": "ORD000266",
  "customer_id": "C0861",
  "order_date": "2026-05-08",
  "order_hour": 22,
  "city": "Bengaluru",
  "city_tier": "Metro",
  "cuisine_category": "North Indian",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 2,
  "order_value_inr": 406,
  "delivery_distance_km": 2.5,
  "promised_eta_min": 30,
  "actual_delivery_min": 134,
  "restaurant_rating": 3.7,
  "customer_age": 35.0,
  "customer_tenure_days": 899,
  "orders_last_90d": 15,
  "avg_order_value_inr": 338,
  "is_high_value_order": false
}
```

Response:

```json
{
  "refund_risk": 0.7508,
  "threshold": 0.2,
  "high_risk": true
}
```

### POST /predict-risk - order with a small delay

Status 200, 54.8 ms

Request:

```json
{
  "order_id": "ORD000002",
  "customer_id": "C0973",
  "order_date": "2026-06-02",
  "order_hour": 16,
  "city": "Hyderabad",
  "city_tier": "Metro",
  "cuisine_category": "Fast Food",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Rain",
  "items_count": 6,
  "order_value_inr": 688,
  "delivery_distance_km": 3.5,
  "promised_eta_min": 29,
  "actual_delivery_min": 37,
  "restaurant_rating": 3.2,
  "customer_age": 26.0,
  "customer_tenure_days": 347,
  "orders_last_90d": 8,
  "avg_order_value_inr": 811,
  "is_high_value_order": false
}
```

Response:

```json
{
  "refund_risk": 0.0886,
  "threshold": 0.2,
  "high_risk": false
}
```

### POST /predict-risk - INVALID: unknown payment mode and zero items

Status 422, 6.7 ms

Request:

```json
{
  "order_id": "ORD000002",
  "customer_id": "C0973",
  "order_date": "2026-06-02",
  "order_hour": 16,
  "city": "Hyderabad",
  "city_tier": "Metro",
  "cuisine_category": "Fast Food",
  "membership_level": "Silver",
  "payment_mode": "Bitcoin",
  "weather": "Rain",
  "items_count": 0,
  "order_value_inr": 688,
  "delivery_distance_km": 3.5,
  "promised_eta_min": 29,
  "actual_delivery_min": 37,
  "restaurant_rating": 3.2,
  "customer_age": 26.0,
  "customer_tenure_days": 347,
  "orders_last_90d": 8,
  "avg_order_value_inr": 811,
  "is_high_value_order": false
}
```

Response:

```json
{
  "detail": [
    {
      "type": "literal_error",
      "loc": [
        "body",
        "payment_mode"
      ],
      "msg": "Input should be 'UPI', 'Card', 'Cash on Delivery' or 'Wallet'",
      "input": "Bitcoin",
      "ctx": {
        "expected": "'UPI', 'Card', 'Cash on Delivery' or 'Wallet'"
      }
    },
    {
      "type": "greater_than_equal",
      "loc": [
        "body",
        "items_count"
      ],
      "msg": "Input should be greater than or equal to 1",
      "input": 0,
      "ctx": {
        "ge": 1
      }
    }
  ]
}
```

### POST /triage - late order

Status 200, 18.1 ms

Request:

```json
{
  "text": "my order has not arrived and it is late"
}
```

Response:

```json
{
  "category": "late_delivery",
  "confidence": 0.6012
}
```

### POST /triage - payment problem

Status 200, 4.9 ms

Request:

```json
{
  "text": "money got debited but the order was not confirmed"
}
```

Response:

```json
{
  "category": "payment_failure",
  "confidence": 0.7633
}
```

### POST /triage - INVALID: empty text

Status 422, 2.3 ms

Request:

```json
{
  "text": "   "
}
```

Response:

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "text"
      ],
      "msg": "String should have at least 1 character",
      "input": "   ",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

### POST /ask - order question

Status 200, 15082.2 ms

Request:

```json
{
  "message": "ORD000266 was very late, what do I get?",
  "session_id": "demo"
}
```

Response:

```json
{
  "answer": "Order ORD000266 has a delay of 104 minutes against the promised time. You get a wallet credit of INR 100. It is added automatically within 24 hours. [P01]",
  "trace": [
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
}
```

### POST /ask - same session, no order ID

Status 200, 97.7 ms

Request:

```json
{
  "message": "Will I get any compensation for it?",
  "session_id": "demo"
}
```

Response:

```json
{
  "answer": "Order ORD000266 has a delay of 104 minutes against the promised time. You get a wallet credit of INR 100. It is added automatically within 24 hours. [P01]",
  "trace": [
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
}
```

### POST /ask - policy question

Status 200, 77.5 ms

Request:

```json
{
  "message": "How long does a card refund take?",
  "session_id": "demo"
}
```

Response:

```json
{
  "answer": "Refund Timelines. Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]",
  "trace": [
    {
      "thought": "No order is needed. The topic is refund_status, so I search the policies.",
      "action": "search_policy",
      "action_input": "How long does a card refund take?",
      "observation": {
        "query": "How long does a card refund take?",
        "results": [
          {
            "id": "P02",
            "text": "Refund Timelines. Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.",
            "score": 0.7109231997946766
          },
          {
            "id": "P05",
            "text": "Failed Payments with Amount Deducted. If money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.",
            "score": 0.4143152600259797
          },
          {
            "id": "P01",
            "text": "Late Delivery Compensation. When an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.",
            "score": 0.39958688460841707
          }
        ]
      }
    }
  ]
}
```

### POST /ask - INVALID: no session_id

Status 422, 1.8 ms

Request:

```json
{
  "message": "Where is my order?"
}
```

Response:

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": [
        "body",
        "session_id"
      ],
      "msg": "Field required",
      "input": {
        "message": "Where is my order?"
      }
    }
  ]
}
```

### All response times

The first call of an endpoint can be slower, because it loads its model.

| endpoint | request | status | time (ms) |
|---|---|---|---|
| /predict-risk | late order | 200 | 118.5 |
| /predict-risk | order with a small delay | 200 | 54.8 |
| /predict-risk | INVALID: unknown payment mode and zero items | 422 | 6.7 |
| /triage | late order | 200 | 18.1 |
| /triage | payment problem | 200 | 4.9 |
| /triage | INVALID: empty text | 422 | 2.3 |
| /ask | order question | 200 | 15082.2 |
| /ask | same session, no order ID | 200 | 97.7 |
| /ask | policy question | 200 | 77.5 |
| /ask | INVALID: no session_id | 422 | 1.8 |

## 3. Batch against real-time

| mode | orders | total (ms) | per order (ms) |
|---|---|---|---|
| predict_one | 100 | 2468.0 | 24.6798 |
| predict_batch | 4000 | 77.6 | 0.0194 |

### Which mode for which use case (

Development mode is useful during testing because it provides detailed execution traces, tool calls and debugging information.
Production mode is suitable for real customer-support usage because it provides a cleaner and controlled interaction.
For Swiggy Care Copilot, development mode helps verify ticket classification, order lookup, refund-risk assessment and policy retrieval.
Production mode can be used when the workflow has been tested and is ready for deployment.
