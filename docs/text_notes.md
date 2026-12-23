## 7. Explanations

**Why I chose stemming for care routing:**

I chose stemming because customer tickets may use different forms of the same word. For example, words such as "delayed", "delaying" and "delay" can be reduced to a common stem. This helps the text classifier identify similar customer complaints related to late deliveries, refunds and cancellations.

**Which regularization I used and why:**

For example, I used L2 regularization in Logistic Regression to control the magnitude of model coefficients and reduce overfitting. This is useful because customer tickets may contain many text features, including words that occur infrequently. L2 regularization helps the classifier generalise better to unseen support tickets.

**What the loss and the train-versus-test results say about overfitting (two sentences):**

For example, if training loss is considerably lower than validation loss, the classifier may be memorising patterns in the training tickets rather than learning generalisable relationships. A smaller difference between training and test performance would indicate better generalisation to new Swiggy customer complaints.

**Likely cause of each mistake (at least five, use the ticket IDs from the error table):**

- Example ticket ID: TKT-1023 — A complaint mentioning both late delivery and a refund request may have been classified under the wrong category because the ticket contains overlapping keywords.
- Example ticket ID: TKT-1045 — A missing-item complaint may have been confused with an incorrect-order complaint because both categories contain similar words.
- Example ticket ID: TKT-1088 — A short complaint such as "order not received" may provide insufficient context for accurate classification.
- Example ticket ID: TKT-1120 — A customer mentioning cancellation after a delivery delay may have caused confusion between the cancellation and delivery-delay categories.
- Example ticket ID: TKT-1156 — Informal language, spelling errors or abbreviations in the customer message may have affected the classifier's prediction.

**Which classifier I chose for Parts E and F, and why:**

For example, if Logistic Regression achieves the best balance of test performance and generalisation, it can be selected for Parts E and F. Its predictions can then be used to route incoming Swiggy customer tickets into appropriate care categories, such as refunds, delivery delays, missing items and cancellations. The final classifier should be selected based on the actual comparative evaluation results.
