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
