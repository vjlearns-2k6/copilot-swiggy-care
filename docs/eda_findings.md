# EDA findings

## (a) and (b) Summary and outliers

| column | min | Q1 | median | Q3 | max | skew | lower fence | upper fence | outliers |
|---|---|---|---|---|---|---|---|---|---|
| order_value_inr | 95.0 | 245.0 | 311.0 | 429.0 | 8874.0 | 12.594 | -31.0 | 705.0 | 410 |
| delivery_distance_km | 0.4 | 2.4 | 3.7 | 5.4 | 14.0 | 1.065 | -2.1 | 9.9 | 105 |
| actual_delivery_min | 13.0 | 39.0 | 49.0 | 59.0 | 290.0 | 2.599 | 9.0 | 89.0 | 105 |
| restaurant_rating | 2.5 | 3.7 | 4.1 | 4.4 | 5.0 | -0.137 | 2.65 | 5.45 | 12 |

## (c) Correlation with refund_requested

| column | correlation |
|---|---|
| actual_delivery_min | 0.3323 |
| restaurant_rating | -0.1226 |
| order_hour | 0.0784 |
| items_count | 0.0503 |
| avg_order_value_inr | 0.0366 |
| orders_last_90d | -0.0364 |
| customer_tenure_days | -0.0175 |
| delivery_distance_km | 0.0161 |
| promised_eta_min | 0.0143 |
| customer_age | -0.0074 |
| order_value_inr | 0.0032 |

## (d) Refund rates

| city_tier | refund rate (%) |
|---|---|
| Metro | 10.05 |
| Tier-2 | 13.1 |

| payment_mode | refund rate (%) |
|---|---|
| Card | 10.77 |
| Cash on Delivery | 12.1 |
| UPI | 10.06 |
| Wallet | 11.33 |

| weather | refund rate (%) |
|---|---|
| Clear | 9.72 |
| Rain | 14.68 |


## What I learned

**Feature dataset overview:**

The engineered feature dataset contains 4,000 observations and 40 columns. No missing values were identified, indicating that the feature-engineering output is complete with respect to missing-value checks.

**Distance-band distribution:**

| Distance band | Number of orders |
|---|---:|
| Very near | 758 |
| Near | 1,471 |
| Medium | 1,313 |
| Far | 458 |
| **Total** | **4,000** |

The near category represents the largest group, with 1,471 orders, followed by the medium category with 1,313 orders. The far category contains the fewest orders, with 458 observations.

**Most skewed column and why (one sentence):**

To be completed using the calculated skewness values of order_value_inr, delivery_distance_km, actual_delivery_min and restaurant_rating.

**Which columns are most linked to refunds:**

To be completed using the correlations of numerical columns with refund_requested, ranked by absolute correlation.

**Which groups have higher refund rates:**

To be completed using refund rates grouped by city_tier, payment_mode and weather.
