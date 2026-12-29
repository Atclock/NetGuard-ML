# Presentation preparation

The presentation has 11 slides. The course rubric requires equal oral participation for group projects. Suggested speaking allocation (adjust together; this is not a record of who performed the work):

| Presenter | Slides | Suggested time |
|---|---|---|
| Yousef Talat AbuZanoneh — 20231502036 | 1–4 | 3 min |
| Ahmad Hamdan — 20231502027 | 5–7 | 3 min |
| Yousef Mustafa — 20239502126 | 8–11 | 3 min |

## Discussion points

1. Introduce the team and the NSL-KDD benchmark.
2. Define the binary classification objective and distinguish offline evaluation from live monitoring.
3. Explain the original dataset, normal/attack labels, 41 input features and 17 test-only attack names.
4. Explain the data audit: no missing values or exact raw-row duplicates. Remove 658 cross-split predictor overlaps, 6 contradictory label records, and 9 remaining duplicate predictor/label records. Split 125,300 clean development records into 100,240 fit and 25,060 validation records; keep all 22,544 test records. Remove a constant input, encode categories, scale numeric predictors and fit transformations only on fit data.
5. Explain the distributions and medians in the training data; zero-byte records do not by themselves identify an attack.
6. Explain the correlation matrix and three derived features: total bytes, log total bytes, source-byte share. This changes 40 base predictors to 43 engineered predictors before one-hot encoding.
7. Summarize Logistic Regression, Decision Tree and Random Forest; compare nine configurations with validation macro F1.
8. Present the held-out test results: Decision Tree leads in observed accuracy (81.27%) and recall (73.14%). Random Forest was selected earlier on validation macro F1 (0.9988).
9. Explain the Random Forest confusion matrix: 8,200 detected attacks, 4,633 missed attacks, 9,447 correctly classified normal connections, and 264 false alarms. Precision is 96.88%, recall is 63.90%, and the false-positive rate is 2.72%.
10. Explain why performance falls on the original test set and why model selection cannot be changed after seeing test results.
11. Conclude that the models detect many benchmark attacks but are not production-ready; point to the dataset and references. Show the optional demo only if the instructor permits additional time.

## Likely questions

**Why is validation nearly 100% but performance drops on the test set?** The validation set samples the cleaned benchmark training distribution; the independent test partition includes 17 attack names absent from development. Distribution shift is a plausible explanation, not proof that all errors are due to those attack types.

**Which classifier is best?** Random Forest was the validation-selected classifier and has the lowest test false-positive rate and highest test ROC AUC (0.9689). Decision Tree has the highest observed test accuracy and macro F1 (0.8126). We report both honestly rather than changing the chosen model using test labels.

**Why not use accuracy alone?** Missing attacks and falsely flagging benign connections have different costs. Precision, recall, F1 and the confusion matrix give more useful evidence.

**Was the optional dashboard required?** No. It demonstrates the saved offline classifier. The notebook, report, model comparison, and slides address the explicit rubric; the dashboard and additional metrics are supporting work.
