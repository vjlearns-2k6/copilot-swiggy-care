# Ticket text report

## 1. Cleaning

| ticket_text | clean | processed |
|---|---|---|
| incomplete order delivered, the raita is absent https://help.example.com/t/6474 | incomplete order delivered the raita is absent | incomplet order deliv raita absent |
| cancelled my order last week and the money has not returned, please help https://help.example.com/t/5162 | cancelled my order last week and the money has not returned please help | cancel order week money not return help |
| how many more days will the refund take to reflect, also why is my dinner so delayed, please help order #ORD003456 | how many more days will the refund take to reflect also why is my dinner so delayed please help | day refund reflect dinner delay help |
| kyc verification is stuck and I cannot continue @support #worstservice | kyc verification is stuck and i cannot continue | kyc verif stuck continu |
| MY ORDER IS VERY LATE, IT WAS SUPPOSED TO ARRIVE 49 MINUTES AGO, VERY DISAPPOINTED order #ORD003975 | my order is very late it was supposed to arrive minutes ago very disappointed | order late suppos arriv minut ago disappoint |

Stemming against lemmatization:

| word | stemming (chosen) | lemmatization |
|---|---|---|
| delivery | deliveri | delivery |
| delivered | deliv | delivered |
| missing | miss | missing |

## 2. Bag of Words and TF-IDF

| matrix | vocabulary size | shape | zero cells (%) |
|---|---|---|---|
| Bag of Words | 173 | (900, 173) | 95.96 |
| TF-IDF | 173 | (900, 173) | 95.96 |

### TF-IDF by hand

Ticket T0545: "I was promised a refund but nothing has come back to my account, very disappointed!!!"

After preprocessing: "promis refund come back account disappoint"

- TF = 1 / 6 = 0.166667
- IDF = log(900 / 129) = log(6.976744) = 1.942582
- TF x IDF = 0.166667 x 1.942582 = 0.323764
- tfidf_manual returns 0.323764

Top five terms of this ticket:

| term | score |
|---|---|
| come | 0.5973 |
| back | 0.492 |
| promis | 0.4689 |
| account | 0.4355 |
| disappoint | 0.4233 |

## 3. Class balance

| category | tickets |
|---|---|
| app_or_account | 150 |
| food_quality | 150 |
| late_delivery | 150 |
| payment_failure | 150 |
| refund_status | 150 |
| wrong_or_missing_item | 150 |

## 4. Classifier 1: TF-IDF + logistic regression

| category | precision | recall | F1 | test tickets |
|---|---|---|---|---|
| app_or_account | 0.9032 | 0.9333 | 0.918 | 30 |
| food_quality | 1.0 | 0.9 | 0.9474 | 30 |
| late_delivery | 0.9355 | 0.9667 | 0.9508 | 30 |
| payment_failure | 0.9375 | 1.0 | 0.9677 | 30 |
| refund_status | 0.931 | 0.9 | 0.9153 | 30 |
| wrong_or_missing_item | 0.9333 | 0.9333 | 0.9333 | 30 |

Macro-F1: **0.9388**

Confusion matrix:

| true / predicted | app_or_account | food_quality | late_delivery | payment_failure | refund_status | wrong_or_missing_item |
|---|---|---|---|---|---|---|
| app_or_account | 28 | 0 | 1 | 1 | 0 | 0 |
| food_quality | 1 | 27 | 0 | 0 | 1 | 1 |
| late_delivery | 1 | 0 | 29 | 0 | 0 | 0 |
| payment_failure | 0 | 0 | 0 | 30 | 0 | 0 |
| refund_status | 1 | 0 | 0 | 1 | 27 | 1 |
| wrong_or_missing_item | 0 | 0 | 1 | 0 | 1 | 28 |

## 5. Classifier 2: MiniLM embeddings + PyTorch network

Layers: 384 -> 128 -> ReLU -> Dropout(0.3) -> 6. Adam, learning rate 0.01, 200 epochs, CrossEntropyLoss on raw logits.

| epoch | training loss |
|---|---|
| 10 | 0.4352 |
| 20 | 0.1051 |
| 30 | 0.045 |
| 40 | 0.0265 |
| 50 | 0.0143 |
| 60 | 0.0104 |
| 70 | 0.0056 |
| 80 | 0.0049 |
| 90 | 0.005 |
| 100 | 0.005 |
| 110 | 0.0041 |
| 120 | 0.004 |
| 130 | 0.0027 |
| 140 | 0.0037 |
| 150 | 0.0028 |
| 160 | 0.0011 |
| 170 | 0.0018 |
| 180 | 0.0017 |
| 190 | 0.0014 |
| 200 | 0.001 |

Train against test (evaluation mode):

| part | loss | accuracy |
|---|---|---|
| train | 0.0005 | 1.0 |
| test | 0.0644 | 0.9778 |

| category | precision | recall | F1 | test tickets |
|---|---|---|---|---|
| app_or_account | 0.9355 | 0.9667 | 0.9508 | 30 |
| food_quality | 1.0 | 0.9667 | 0.9831 | 30 |
| late_delivery | 1.0 | 0.9667 | 0.9831 | 30 |
| payment_failure | 0.9677 | 1.0 | 0.9836 | 30 |
| refund_status | 0.9667 | 0.9667 | 0.9667 | 30 |
| wrong_or_missing_item | 1.0 | 1.0 | 1.0 | 30 |

Macro-F1: **0.9779**

Confusion matrix:

| true / predicted | app_or_account | food_quality | late_delivery | payment_failure | refund_status | wrong_or_missing_item |
|---|---|---|---|---|---|---|
| app_or_account | 29 | 0 | 0 | 1 | 0 | 0 |
| food_quality | 0 | 29 | 0 | 0 | 1 | 0 |
| late_delivery | 1 | 0 | 29 | 0 | 0 | 0 |
| payment_failure | 0 | 0 | 0 | 30 | 0 | 0 |
| refund_status | 1 | 0 | 0 | 0 | 29 | 0 |
| wrong_or_missing_item | 0 | 0 | 0 | 0 | 0 | 30 |

## 6. Comparison and errors

| score | TF-IDF + LR | MiniLM + network |
|---|---|---|
| macro-F1 | 0.9388 | 0.9779 |
| F1 app_or_account | 0.918 | 0.9508 |
| F1 food_quality | 0.9474 | 0.9831 |
| F1 late_delivery | 0.9508 | 0.9831 |
| F1 payment_failure | 0.9677 | 0.9836 |
| F1 refund_status | 0.9153 | 0.9667 |
| F1 wrong_or_missing_item | 0.9333 | 1.0 |

Mistakes by MiniLM + network: 4 of 180

Mistakes by TF-IDF + LR: 11 of 180

| ticket | classifier | text | true | predicted | has second complaint |
|---|---|---|---|---|---|
| T0514 | MiniLM + network | cancelled my order last week and the money has not returned, also the app crashes every time I open the cart, thanks order #ORD000755 @support #worstservice | refund_status | app_or_account | yes |
| T0646 | MiniLM + network | The food was cold and tasted stale when it arrived, also i was promised a refund but nothing has come back to my account, this is urgent!!! | food_quality | refund_status | yes |
| T0091 | MiniLM + network | the delivery partner is taking forever and the tracker is stuck, also the promo code field does not load and the screen goes blank | late_delivery | app_or_account | yes |
| T0756 | MiniLM + network | unable to update my delivery address in the application, also the wallet payment did not go through yet money is gone order #ORD001761 | app_or_account | payment_failure | yes |
| T0596 | TF-IDF + LR | Cancelled my order last week and the money has not returned, also they packed the wrong item and forgot the extra side, this is urgent!!! | refund_status | wrong_or_missing_item | yes |
| T0273 | TF-IDF + LR | the masala dosa I paid for is missing in the delivery, also I was promised a refund but nothing has come back to my account | wrong_or_missing_item | refund_status | yes |
| T0547 | TF-IDF + LR | refund shows processed but I have not received it in my bank, also transaction declined error but balance reduced, thanks | refund_status | payment_failure | yes |
| T0177 | TF-IDF + LR | MY COLD COFFEE WAS NOT IN THE PACKAGE AT ALL, ALSO THE DELIVERY PARTNER IS TAKING FOREVER AND THE TRACKER IS STUCK order #ORD000288 @support #worstservice | wrong_or_missing_item | late_delivery | yes |
| T0744 | TF-IDF + LR | FOUND A HAIR IN MY BUTTER NAAN, THIS IS UNHYGIENIC, ALSO THE APP CRASHES EVERY TIME I OPEN THE CART | food_quality | app_or_account | yes |
| T0836 | TF-IDF + LR | kyc verification is stuck and I cannot continue, also the delivery partner is taking forever and the tracker is stuck | app_or_account | late_delivery | yes |
| T0685 | TF-IDF + LR | the masala dosa was spilled everywhere and the packing was leaking, also the item I paid for is missing in the delivery order #ORD001101 | food_quality | wrong_or_missing_item | yes |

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
