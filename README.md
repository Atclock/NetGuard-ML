# NetGuard ML

**CE477 — Machine Learning Basics, German Jordanian University**  
Yousef Talat AbuZanoneh — 20231502036  
Ahmad Hamdan — 20231502027  
Yousef Mustafa — 20239502126

NetGuard ML is a reproducible **offline binary intrusion-detection benchmark**. It classifies NSL-KDD connection records as normal (0) or attack (1), compares three supervised classifiers, and examines the trade-off between missed attacks and false alerts. It does not monitor live traffic or claim production-level detection.

## Results

The validation-selected classifier is a Random Forest (100 trees, max depth 22, engineered features, 0.50 threshold). Its validation macro F1 was **0.9988**. The test partition is substantially more challenging.

| Validation-selected configuration | Test accuracy | Attack precision | Attack recall | Attack F1 | Macro F1 | FPR | ROC AUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random Forest | 78.28% | 96.88% | 63.90% | 0.7701 | 0.7821 | 2.72% | 0.9689 |
| Decision Tree | **81.27%** | 92.36% | **73.14%** | **0.8164** | **0.8126** | 7.99% | 0.8446 |
| Logistic Regression | 75.41% | 91.94% | 62.25% | 0.7424 | 0.7536 | 7.21% | 0.8770 |

Decision Tree has the highest observed **test** macro F1. Random Forest remains the selected model because it won on validation before the held-out labels were evaluated; it also has the strongest test ROC AUC and lowest false-positive rate. It missed 4,633 attacks and flagged 264 normal records (2.72% FPR). High validation scores therefore must not be interpreted as ready-for-deployment performance.

![Held-out model comparison](results/figures/model_comparison.png)

## Reproduce

Tested on Python 3.12.16 and scikit-learn 1.8.0. Run from the repository root:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m src.download_data
python -m src.train
python -m unittest discover -s tests -v
streamlit run dashboard/app.py
```

The data acquisition script verifies SHA-256 hashes; raw data files are intentionally excluded from Git. If automatic download is unavailable, use the links in [data/README.md](data/README.md) and put both TXT files in `data/`.

The notebook is already executed with recorded outputs. To open and rerun interactively:

```bash
jupyter lab notebooks/intrusion_detection.ipynb
```

Or regenerate and execute the notebook using the in-process IPython runner (it does not require opening a local Jupyter kernel connection):

```bash
python -m src.build_notebook --execute
```

The dashboard supports 41-column named CSV files and original 43-column NSL-KDD TXT files. The example file contains 24 held-out feature-only records. The model file includes the fitted preprocessing pipeline, configuration and operating threshold; only load trusted joblib artifacts. Prediction scores are not calibrated probabilities.

## Workflow

1. Obtain original train/test files (125,973 / 22,544 records); check hashes, schema, counts and label balance.
2. No missing raw fields or full-row duplicates. Remove 658 overlapping development rows using exact 41-feature hashes (no test labels), 6 contradictory rows and 9 duplicated predictor/label vectors. Retain the original test benchmark.
3. Stratified 80/20 split of 125,300 cleaned development rows: 100,240 fit and 25,060 validation. Remove one constant predictor detected on fit. Exclude attack name and difficulty from input.
4. Fitting-only EDA: label counts, log byte histograms, boxplot, scatter plot, Spearman heatmap. Median source/destination bytes: normal 233/380, attack 0/0.
5. Fit median/mode imputers, one-hot encoding and numeric standard scaling inside each pipeline. Compare 40 base input features with 43 (total bytes, log1p total, source share).
6. Train nine candidates (three models, two baseline representations plus one alternative setting per model). Select configurations by validation macro F1. Sweep threshold on validation, selecting 0.50. Evaluate predetermined configurations on full held-out test.
7. Compute accuracy, attack precision/recall/F1, macro F1, FPR/FNR, confusion matrix, ROC AUC and average precision. Compare against validation; calculate validation permutation importance. Save results and selected pipeline.

## Deliverables and rubric

| Grading criterion | Points | Evidence |
|---|---:|---|
| Idea / problem definition | 10 | Notebook §1, report §1, slides 1–2 |
| Dataset / source credibility | 10 | data/README.md, report §2, slide 3, data audit |
| Preprocessing | 15 | Notebook §2, report §3, slide 4, code/tests |
| EDA | 10 | Notebook §3, report §4, slides 5–6, five EDA figures |
| Implementation | 15 | src/netguard.py, notebook §4, report §5, slide 7 |
| Evaluation | 15 | results/, report §6, slides 8–10 |
| Comparison / justification | 10 | Nine validation experiments, test table, report §5–6, slides 7–10 |
| Final Word report | 8 | [NetGuard_ML_Report.docx](docs/NetGuard_ML_Report.docx) |
| PowerPoint + oral delivery | 7 | [NetGuard_ML_Presentation.pptx](docs/NetGuard_ML_Presentation.pptx), 11 slides with notes; oral delivery by student(s) |

This checklist maps requirements to evidence; it is not a grade prediction.

## Repository structure

- `notebooks/intrusion_detection.ipynb` — executed study
- `src/netguard.py` — data audit, cleaning, plots, modeling, evaluation and feature importance
- `src/train.py`, `src/download_data.py`, `src/predict.py` — CLI training, acquisition and inference
- `models/netguard.joblib` — fitted model bundle
- `results/` — CSV/JSON metrics, predictions and reproducible figures
- `dashboard/app.py` — optional offline CSV/TXT inference demonstration
- `tests/test_pipeline.py` — four checks, all passed in the authoring environment
- `docs/` — report and presentation with generation sources

## Data and references

- Official documentation: [Canadian Institute for Cybersecurity, UNB, NSL-KDD](https://www.unb.ca/cic/datasets/nsl.html).
- Actual file download source: [Jehuty4949/NSL_KDD](https://github.com/Jehuty4949/NSL_KDD), full KDDTrain+.txt and KDDTest+.txt.
- Course-suggested alternative: [Kaggle NSL-KDD](https://www.kaggle.com/datasets/hassanamin/nslkdd).
- M. Tavallaee, E. Bagheri, W. Lu, and A. A. Ghorbani, “A detailed analysis of the KDD CUP 99 data set,” CISDA 2009. DOI: [10.1109/CISDA.2009.5356528](https://doi.org/10.1109/CISDA.2009.5356528).
- F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” JMLR 12, 2825–2830 (2011).

## Limitations

Legacy simulated benchmark; a single split and restricted tuning grid; 17 test-only attack names; uncalibrated scores; feature overlap audit excludes exact repeats but does not remove every possible distributional dependence. The model is not intended for direct security deployment. Additional modern data and independent validation are necessary.
