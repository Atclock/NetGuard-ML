"""Generate the teaching notebook and optionally execute it."""
import nbformat as nbf
from nbclient import NotebookClient
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
m=nbf.v4.new_markdown_cell
c=nbf.v4.new_code_cell
cells=[
m("""# NetGuard ML: Network intrusion detection
**Yousef Talat AbuZanoneh — 20231502036**  
**Ahmad Hamdan — 20231502027**  
**Yousef Mustafa — 20239502126**  
CE477 Machine Learning Basics, German Jordanian University

## 1. Problem definition
The objective is binary classification of network connection records (normal = 0, attack = 1). The question is which classifier balances attack recall and false alerts while achieving high macro F1. The benchmark is offline and not a production detector.

Dataset: [NSL-KDD documentation, Canadian Institute for Cybersecurity](https://www.unb.ca/cic/datasets/nsl.html) and [download mirror](https://github.com/Jehuty4949/NSL_KDD). Citation: Tavallaee, Bagheri, Lu & Ghorbani (2009), *A detailed analysis of the KDD CUP 99 data set*, CISDA 2009, doi:10.1109/CISDA.2009.5356528."""),
c("""from pathlib import Path
import sys
ROOT = Path.cwd()
if not (ROOT / 'src').exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))
import pandas as pd
from IPython.display import display, Image, Markdown
from src.netguard import prepare, eda, train_experiments, dump_json, FEATURES, ENGINEERED
(ROOT / 'results/figures').mkdir(parents=True, exist_ok=True)"""),
m("""## 2. Inspect and preprocess the data
Use the supplied full training and testing partitions. Check missing data and exact duplicates. Exclude difficulty (benchmark metadata) and the original attack name from the predictors. Remove cross-split exact predictor overlaps from development records and remove contradictory training predictor patterns. Keep the benchmark test records intact after raw duplicate checks. Split the cleaned development set into 80% fit and 20% validation, stratified by binary label, seed 42. Remove constant predictors detected on the fit partition. Fit imputation, one-hot encoding and numerical standardization inside each model pipeline, using fit data only."""),
c("""fit, val, test, usable, audit = prepare(ROOT)
dump_json(ROOT/'results/data_audit.json', audit)
display(pd.Series(audit, name='Audit').to_frame())
display(fit[usable + ['label']].head())"""),
m("""## 3. Exploratory data analysis
Charts are based on training data, not the held-out test labels. A logarithmic display helps interpret the heavily skewed byte counts. Box plots and scatter plots illustrate differing distributions without implying perfect separation. The Spearman heatmap reveals monotonic associations rather than causal relations."""),
c("""medians, corr = eda(fit, ROOT)
display(medians)
for name in ['class_distribution','histograms','boxplot','scatter','correlation']:
    display(Image(filename=str(ROOT/'results/figures'/f'{name}.png')))
display(corr['label'].sort_values(ascending=False))"""),
c("""display(Markdown(f'''
**Observations.** The training partition contains {audit["fit_class"][0]:,} normal records and {audit["fit_class"][1]:,} attack records. Median source traffic is {medians.loc[0,"src_bytes"]:,.0f} bytes for normal records versus {medians.loc[1,"src_bytes"]:,.0f} for attack records; median destination bytes are {medians.loc[0,"dst_bytes"]:,.0f} versus {medians.loc[1,"dst_bytes"]:,.0f}. Features with the largest absolute Spearman associations with the label are {", ".join(corr["label"].drop("label").abs().nlargest(3).index)}. These are candidate signals, not causal effects.
'''))"""),
m("""## 4. Modeling and feature-engineering experiment
Compare Logistic Regression, Decision Tree and Random Forest. For each model, first compare a base representation against three engineered features (total bytes, log1p total bytes, source-byte share). Then evaluate one alternative hyperparameter configuration for its better representation. Choose the candidate for each algorithm and the overall winner using development validation macro F1. Tune an attack-score threshold on validation only. All final test metrics are calculated after model and threshold selection. The experiment implementation is in `src/netguard.py`; the standalone command is `python -m src.train`."""),
c("""validation, selected, test_metrics, importance, summary = train_experiments(fit, val, test, usable, ROOT)
display(validation[['model','representation','config','params','accuracy','recall','fpr','macro_f1']].round(4))
display(selected[['model','representation','config','macro_f1']].round(4))"""),
m("""## 5. Evaluation and comparison
Positive-class precision, recall and F1 refer to attacks. Macro F1 equally weights the normal and attack classes. False positive rate = FP/(FP+TN); false negative rate = FN/(FN+TP). ROC-AUC and average precision summarize the continuous score. The following test metrics use the same 0.5 threshold for all three selected model configurations."""),
c("""display(test_metrics[['model','accuracy','precision','recall','f1','macro_f1','fpr','fnr','roc_auc','average_precision']].round(4))
for name in ['model_comparison','confusion_matrices','curves']:
    display(Image(filename=str(ROOT/'results/figures'/f'{name}.png')))"""),
m("""## 6. Threshold and feature importance
The threshold is selected using validation macro F1 only, and then applied to the untouched benchmark test set. Permutation importance measures validation macro F1 decrease when individual input features are shuffled (3 repeats, 2,200 records). Correlated or redundant variables can share importance; the score is not a causal measure."""),
c("""display(pd.read_csv(ROOT/'results/validation_threshold_sweep.csv')[['threshold','macro_f1','recall','fpr']].round(4))
display(pd.DataFrame([summary['default_test'],summary['selected_threshold_test']],index=['Default 0.5','Selected validation threshold']).round(4))
display(importance.head(10).round(4))
for name in ['threshold','importance']:
    display(Image(filename=str(ROOT/'results/figures'/f'{name}.png')))"""),
m("""## 7. Conclusion and limitations"""),
c("""a=summary['default_test']; b=summary['selected_threshold_test']
test_best=test_metrics.loc[test_metrics.macro_f1.idxmax()]
display(Markdown(f'''
**Selected model:** {summary["winner"]} ({summary["representation"]} features, {summary["config"]} configuration), chosen by validation macro F1 = {summary["validation_macro_f1"]:.4f}. At threshold 0.50 it achieved test accuracy {a["accuracy"]:.2%}, attack precision {a["precision"]:.2%}, attack recall {a["recall"]:.2%}, macro F1 {a["macro_f1"]:.4f}, and FPR {a["fpr"]:.2%}. The highest observed test macro F1 was {test_best.macro_f1:.4f} ({test_best.model}); the validation-selected model remains fixed.

The validation-selected threshold {summary["threshold"]:.2f} yielded test recall {b["recall"]:.2%} and FPR {b["fpr"]:.2%}, with {b["fn"]:,} missed attacks and {b["fp"]:,} false alerts. The top validation permutation-importance features were {", ".join(importance.feature.head(3))}. These are predictive signals, not causal conclusions.

**Limitations:** NSL-KDD is a legacy, simulated benchmark and not representative of all modern network traffic. Exact-overlap filtering reduces leakage but does not eliminate all distributional dependence. One fixed split and a small tuning grid limit generalizability; the scores are uncalibrated model scores, not guaranteed risk probabilities. No live-network capability is claimed.
'''))""")]
nb=nbf.v4.new_notebook(cells=cells,metadata={"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python"}})
p=root/"notebooks/intrusion_detection.ipynb"
nbf.write(nb,p)
if "--execute" in sys.argv:
    # Execute in an in-process IPython shell (no local server or sockets needed).
    from IPython.core.interactiveshell import InteractiveShell
    from IPython.utils.capture import capture_output
    import os
    os.chdir(root)
    shell=InteractiveShell.instance()
    counter=0
    try:
        for cell in nb.cells:
            if cell.cell_type != "code":
                continue
            counter += 1
            print(f"Executing cell {counter}",flush=True)
            with capture_output() as captured:
                result=shell.run_cell(cell.source, store_history=True)
            cell.execution_count=counter
            cell.outputs=[]
            if captured.stdout:
                cell.outputs.append(nbf.v4.new_output("stream",name="stdout",text=captured.stdout))
            if captured.stderr:
                cell.outputs.append(nbf.v4.new_output("stream",name="stderr",text=captured.stderr))
            for output in captured.outputs:
                cell.outputs.append(nbf.v4.new_output("display_data",data=output.data,metadata=output.metadata))
            nbf.write(nb,p)
            if result.error_before_exec or result.error_in_exec:
                print(captured.stdout,captured.stderr,flush=True)
                raise result.error_before_exec or result.error_in_exec
            print(captured.stdout,flush=True)
    finally:
        nbf.write(nb,p)
    print(p)
