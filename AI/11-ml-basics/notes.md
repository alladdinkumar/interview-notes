---
title: Machine learning basics for testers
priority: 2
jd: Classic ML basics
---
## Keywords to say
training, validation and test set · supervised and unsupervised · overfitting · precision and recall · F1 · confusion matrix · ROC-AUC · class imbalance · data leakage · drift · baseline · feature

## 30-second answer
Machine learning finds rules from examples and does not have them written by hand. I test it in three places: the **data** (complete, representative, no leakage), the **model** (metrics on unseen data, by group, against a simple baseline), and the **system** around it (same features in training and in use, drift, fallback). The choice of metric depends on the cost of errors: **recall** when missing something is expensive, **precision** when false alarms are.

## Learn
### Words
| Term | Meaning |
|---|---|
| Supervised | Learns from labelled examples: classification, regression |
| Unsupervised | Finds structure without labels: clustering |
| Reinforcement | Learns from rewards for actions |
| Overfitting | Excellent on training data, poor on new data |
| Underfitting | Poor on both: too simple |
| Regularisation | A penalty for complexity, against overfitting |
| Drift | The real world moves away from the training data |

### Confusion matrix, with a testing example
A model predicts which of 1,000 tests will fail. Really, 50 fail.

| | Predicted fail | Predicted pass |
|---|---:|---:|
| **Really fails** | 40 (TP) | 10 (FN) |
| **Really passes** | 60 (FP) | 890 (TN) |

- **Accuracy** = (40 + 890) ÷ 1,000 = 93%. But always saying "pass" gives 95%!
- **Precision** = 40 ÷ 100 = 40%: of the alarms, how many are real?
- **Recall** = 40 ÷ 50 = 80%: of the real failures, how many were found?
- **F1** = 2 × 0.4 × 0.8 ÷ 1.2 = 0.53

{{code: metrics.py#metrics}}

### Data leakage
Information from the future or from the answer slips into training. Examples: scaling with statistics of the complete data, the same customer in training and test, a field that is filled only **after** the event. Sign: results that are too good.

## Interview questions
### What is the difference between AI, machine learning, deep learning and generative AI?
AI is the whole field. Machine learning is the part that learns from data. Deep learning uses neural networks with many layers. Generative AI produces new content, and LLMs are its text form.

### How do you test a machine learning model?
Data checks, then metrics on unseen data against a baseline, then results by group, then robustness to small changes, then behaviour tests: invariance (a changed name must not change a credit decision), direction (more income must not lower the limit), and simple must-pass cases. Then the service around it, as usual.

### Precision or recall: which is more important?
It depends on the cost. Cancer screening or fraud: recall, because a miss is expensive. Spam filter: precision, since losing a real mail is worse. The threshold moves one against the other, and the business should choose the point.

### Why is accuracy misleading?
With rare events, doing nothing scores high, as in the example: 95% by always saying "pass". For imbalanced data I use precision, recall, F1 or the area under the precision-recall curve.

### What is overfitting? How do you detect and prevent it?
Training score high, validation score clearly lower. Counter: more or more varied data, a simpler model, regularisation, early stopping, cross-validation.

### Why three sets: training, validation and test?
Learn on the first, choose settings on the second, judge **once** on the third. If I choose with the test set, it becomes training data in disguise. For data in time order I split by time, not at random.

### What is cross-validation?
Split into k parts, train k times, each time testing on a different part, and average. It gives a more stable estimate with little data. Not suitable without changes for time series.

### What is drift, and how do you detect it?
**Data drift**: inputs change. **Concept drift**: the relation between input and answer changes. I compare distributions of inputs and predictions with training, watch the metric when real answers arrive, and define when to retrain.

### How do you test the data pipeline?
Schema, ranges, missing values, duplicates, freshness, row counts between steps, and distribution compared with last week. Bad data does not raise an exception. It only makes the model quietly worse.

### What is training-serving skew?
The feature is calculated differently in training and in production, for example another time zone or rounding. The test sends the same raw record through both paths and compares the features.

### How does a decision tree differ from a random forest or gradient boosting?
One tree is easy to explain, but overfits. A forest averages many independent trees. Boosting builds trees one after another, each correcting the last, and is often the best for tables, but needs more tuning.

### How do you use ML in testing?
Choosing tests by change, predicting flaky tests, grouping failures, anomaly detection in performance data. I always compare with a simple rule first. "Run the tests that failed recently" is hard to beat.

## Traps
- Quoting 99% accuracy without the share of positives.
- Using the test set to choose the model.
- Testing the model and forgetting the data and the service.
- No baseline.

## Lead angle
Ask first: "What does each kind of mistake cost?" It decides the metric, the threshold and the release rule, and it is a business question that data teams often have not asked.
