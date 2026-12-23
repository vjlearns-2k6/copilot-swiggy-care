# Data audit

- Shape: (4080, 21)
- Duplicate rows: 80

## Types and missing values

| column | dtype | missing |
|---|---|---|
| order_id | object | 0 |
| customer_id | object | 0 |
| order_date | object | 0 |
| order_hour | int64 | 0 |
| city | object | 0 |
| city_tier | object | 0 |
| cuisine_category | object | 0 |
| membership_level | object | 0 |
| payment_mode | object | 0 |
| weather | object | 0 |
| items_count | int64 | 0 |
| order_value_inr | int64 | 0 |
| delivery_distance_km | float64 | 0 |
| promised_eta_min | int64 | 0 |
| actual_delivery_min | int64 | 0 |
| restaurant_rating | float64 | 169 |
| customer_age | float64 | 195 |
| customer_tenure_days | int64 | 0 |
| orders_last_90d | int64 | 0 |
| avg_order_value_inr | int64 | 0 |
| refund_requested | int64 | 0 |

## Numeric summary

| column | count | mean | std | min | 25% | 50% | 75% | max |
|---|---|---|---|---|---|---|---|---|
| order_hour | 4080.0 | 17.283 | 3.78 | 10.0 | 14.0 | 18.0 | 20.0 | 23.0 |
| items_count | 4080.0 | 3.589 | 1.584 | 1.0 | 2.0 | 3.0 | 5.0 | 9.0 |
| order_value_inr | 4080.0 | 397.344 | 370.4 | 95.0 | 244.75 | 312.0 | 430.0 | 8874.0 |
| delivery_distance_km | 4080.0 | 4.132 | 2.369 | 0.4 | 2.4 | 3.7 | 5.4 | 14.0 |
| promised_eta_min | 4080.0 | 36.512 | 9.917 | 15.0 | 29.0 | 35.0 | 42.0 | 80.0 |
| actual_delivery_min | 4080.0 | 50.958 | 18.84 | 13.0 | 39.0 | 49.0 | 59.0 | 290.0 |
| restaurant_rating | 3911.0 | 4.084 | 0.492 | 2.5 | 3.7 | 4.1 | 4.4 | 5.0 |
| customer_age | 3885.0 | 40.798 | 13.889 | 18.0 | 28.0 | 41.0 | 53.0 | 65.0 |
| customer_tenure_days | 4080.0 | 557.574 | 293.422 | 3.0 | 417.75 | 588.0 | 755.0 | 1309.0 |
| orders_last_90d | 4080.0 | 10.913 | 5.775 | 1.0 | 5.0 | 13.0 | 15.0 | 22.0 |
| avg_order_value_inr | 4080.0 | 370.72 | 184.174 | 156.0 | 262.0 | 298.5 | 355.0 | 963.0 |
| refund_requested | 4080.0 | 0.107 | 0.309 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 |

## Cleaning choices

**Why I filled missing ratings and ages with the median:**

Missing values in `restaurant_rating` and `customer_age` were replaced with the respective column medians. The median is less sensitive to extreme observations than the mean and provides a representative central value. This is particularly suitable for customer age and restaurant ratings because unusual values can distort the mean.

**Why I marked high-value orders and did not delete them:**

High-value orders were identified using the 1.5 × IQR rule and marked using the boolean column `is_high_value_order`. These observations were retained because they may represent genuine high-value transactions rather than data-entry errors. Removing them could result in the loss of useful information and reduce the model's ability to identify refund patterns associated with high-value orders.

**Distance bands:**

The manually selected distance-band edges are 0, 2, 4, 7 and 15 km. They cover every order because the observed delivery distances range from 0.4 to 14 km. The bands are used to represent delivery distance in meaningful categories without losing the original numerical distance information.

**Why alphabetical codes are wrong for membership level (two sentences):**

Alphabetical encoding does not necessarily preserve the actual hierarchy of membership levels and may assign numerical values that imply an incorrect order. Therefore, an explicit ordinal mapping of Basic = 0, Silver = 1 and Gold = 2 was used to preserve the increasing membership level.

**Why scaling is done later in Part B:**

Feature scaling is performed during model development in Part B rather than during feature engineering in Part A. This allows scaling parameters to be learned from the training data only and then applied to the test data, reducing the risk of data leakage.

**Known simplification:**

The medians and IQR limits used during cleaning and feature engineering, as well as the customer segments developed in Part B, are calculated using all available rows, including observations that subsequently enter the test set. This is a known methodological simplification and potential source of information leakage that should be considered when interpreting model performance.
