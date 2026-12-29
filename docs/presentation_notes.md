# Presentation preparation

The deck has 11 slides and speaker notes. Suggested 8–10 minute delivery (adapt to instructor's actual time limit):
1. State the objective and explain the normal/attack labels.
2. Explain the false-positive versus missed-attack trade-off.
3. Identify the source and explain why difficulty and attack name were excluded from predictors.
4. Walk through the exact cleaning and validation split.
5. Interpret the class balance and traffic distributions; do not just read the plots.
6. Explain linear, tree and ensemble classifier differences.
7. Explain why the model was chosen on validation rather than the held-out test.
8. Distinguish the highest held-out macro F1 (Decision Tree) from the frozen model (Random Forest).
9. Interpret the confusion counts. A low FPR is not the same as high recall.
10. Discuss AUC and the limits of permutation importance.
11. Repeat the limitations and show the optional dashboard if time permits.

If asked why validation is near 100% but test results are lower: the development split samples the same benchmark training distribution; the supplied test set includes 17 attack names absent from cleaned development. This distribution shift is a plausible explanation, not a proof that all errors are due to unseen types. No test-label-dependent tuning was performed.

If asked which classifier is best: the forest is the pre-specified validation winner and has the lowest observed FPR/highest AUC, while the tree has highest observed test accuracy/macro F1. A production choice would depend on costs and new independent validation.

The course rubric calls for equal oral participation when working as a team. Allocate sections among your actual team members; names and contributions were not assumed.
