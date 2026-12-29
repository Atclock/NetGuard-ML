"""Generate the Word report from this repository's measured results."""
from pathlib import Path
import json
import pandas as pd
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[1]
res=ROOT/"results"; fig=res/"figures"
A=json.loads((res/"data_audit.json").read_text()); S=json.loads((res/"summary.json").read_text())
T=pd.read_csv(res/"test_metrics.csv"); V=pd.read_csv(res/"validation_experiments.csv"); I=pd.read_csv(res/"feature_importance.csv")
M=S["selected_threshold_test"]; pct=lambda x:f"{x*100:.2f}%"
doc=Document(); sec=doc.sections[0]; sec.top_margin=Inches(.8); sec.bottom_margin=Inches(.8); sec.left_margin=Inches(.88); sec.right_margin=Inches(.88)
sec.page_width=Inches(8.27); sec.page_height=Inches(11.69)
s=doc.styles["Normal"]; s.font.name="Times New Roman"; s.font.size=Pt(11.5)
s.paragraph_format.space_after=Pt(7); s.paragraph_format.line_spacing=1.10
for name,size in [("Title",31),("Heading 1",21),("Heading 2",14),("Heading 3",12)]:
    st=doc.styles[name];st.font.name="Cambria";st.font.size=Pt(size);st.font.color.rgb=RGBColor.from_string("17374C"); st.font.bold=True
header=sec.header.paragraphs[0]; header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
r=header.add_run("NETGUARD ML  |  CE477 Machine Learning Basics");r.font.name="Calibri";r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string("537083")
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
footer.add_run("NetGuard ML   •   ").font.size=Pt(9)
field=OxmlElement("w:fldSimple");field.set(qn("w:instr"),"PAGE");footer._p.append(field)
def p(t=""):return doc.add_paragraph(t)
def h(t):doc.add_heading(t,level=1)
def h2(t):doc.add_heading(t,level=2)
def page():doc.add_page_break()
def cap(t):
    q=p(t);q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.space_after=Pt(9)
    for r in q.runs:r.italic=True;r.font.size=Pt(10)
def pic(name,width,caption):
    q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.space_after=Pt(1)
    q.add_run().add_picture(str(fig/(name+".png")),width=Inches(width));cap(caption)
def table(headers,rows):
    t=doc.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.style="Light Shading Accent 1"
    for j,x in enumerate(headers):t.rows[0].cells[j].text=str(x)
    for row in rows:
        cells=t.add_row().cells
        for j,x in enumerate(row):cells[j].text=str(x)
    for n,row in enumerate(t.rows):
        for c in row.cells:
            c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for q in c.paragraphs:
                q.paragraph_format.space_after=Pt(3);q.paragraph_format.space_before=Pt(3)
                for run in q.runs:run.font.name="Calibri";run.font.size=Pt(10);run.bold=n==0
    p().paragraph_format.space_after=Pt(0)
doc.core_properties.title="NetGuard ML: Network intrusion detection"
doc.core_properties.author="Yousef Talat AbuZanoneh"
q=p("GERMAN JORDANIAN UNIVERSITY");q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.runs[0].bold=True;q.runs[0].font.size=Pt(14)
q=p("School of Electrical Engineering and Information Technology\nCE477 • Machine Learning Basics");q.alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()
q=doc.add_heading("NetGuard ML",0);q.alignment=WD_ALIGN_PARAGRAPH.CENTER
q=p("Binary Network Intrusion Detection\nA comparative supervised learning study using NSL-KDD");q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.runs[0].font.size=Pt(16)
q=p("Yousef Talat AbuZanoneh  |  20231502036\n29 December 2026");q.alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()
h2("Abstract")
p(f"Network intrusion detection aims to identify potentially malicious connections without overwhelming analysts with false alerts. This project compares Logistic Regression, Decision Tree and Random Forest classifiers using the public NSL-KDD benchmark. After auditing duplicates, excluding benchmark metadata, and removing exact train/test predictor overlap from development records, {A['fit_rows']:,} records were used to fit models, {A['validation_rows']:,} for validation, and {A['test_rows']:,} for held-out evaluation. Three additional traffic-volume features and alternative hyperparameters were evaluated. Random Forest achieved the highest development validation macro F1 ({S['validation_macro_f1']:.4f}) and was selected before test evaluation. Its held-out accuracy was {pct(M['accuracy'])}, attack precision {pct(M['precision'])}, recall {pct(M['recall'])} and ROC AUC {M['roc_auc']:.4f}. The Decision Tree achieved higher test macro F1, revealing the gap between development and test distributions. The results demonstrate the importance of reporting multiple metrics and preserving a separate evaluation set. The project includes a reproducible Python pipeline, executed notebook and offline inference demonstration.")
q=p("Keywords: intrusion detection, classification, NSL-KDD, supervised learning, false positives");q.runs[0].italic=True
page()
h("1. Introduction")
p("Network traffic includes many legitimate activities as well as connections associated with malicious behavior. Inspecting every record manually is impractical. A supervised learning system can learn statistical patterns from historical labeled connection data and classify new records as normal or attack, supporting rather than replacing human triage.")
h2("Problem definition and objectives")
p("The problem is binary classification of one connection record at a time: normal (0) or attack (1). The research question is which of three classifiers provides the strongest validation macro F1 while maintaining useful attack recall and a low false-positive rate on the supplied held-out partition. Macro F1 gives normal and attack categories equal weight. Recall captures missed attacks and false-positive rate captures false alarms among normal records.")
p("The scope is an offline experiment, not a live intrusion prevention system. The objective is to compare feature representations and tuning choices reproducibly, measure out-of-distribution benchmark performance, and present limitations clearly.")
h("2. Dataset description")
p("NSL-KDD is the revised KDD Cup 1999 benchmark from the Canadian Institute for Cybersecurity at the University of New Brunswick [1, 2]. The official dataset is the suggested course project topic (idea 19). The two full source files were acquired from a public mirror [3] and verified with recorded SHA-256 digests in data_audit.json. The provided Kaggle listing is an alternative access point [4]; the mirror is the actual download source.")
table(["Partition","Records","Normal","Attack"],[
    ["KDDTrain+.txt",f"{A['train_raw']:,}","67,343","58,630"],["KDDTest+.txt",f"{A['test_raw']:,}","9,711","12,833"]])
p("Each raw row contains 41 predictors, the attack-name label and a difficulty score. Three predictors are categorical (protocol_type, service, flag); the remaining 38 are numeric. Representative numerical features include connection duration, bytes sent in each direction, host connection counts and error-rate statistics. Attack names are collapsed to one attack category. Difficulty is dataset metadata, not an observable predictor.")
p(f"The supplied test set contains {len(A['test_only_attack_types'])} attack names not present in cleaned development data; its attack proportion is {pct(A['test_class']['1']/A['test_rows'])}, versus {pct(A['fit_class']['1']/A['fit_rows'])} in the fitting set. This makes the held-out partition a more challenging generalization test than a random internal split.")
page()
h("3. Preprocessing and experimental design")
table(["Operation","Measured action and justification"],[
    ["Missing values","0 missing raw fields in both sets. Median numeric and most-frequent categorical imputation remain in pipeline for future records."],
    ["Exact duplicates","0 exact raw rows in either file. Removed 658 development rows with predictor vectors also in test; no test labels were consulted."],
    ["Conflicting / repeated vectors","Removed 6 contradictory labeled development rows and 9 same-label repeated predictor rows. Preserved 3 repeated test predictor/label rows to maintain the supplied test benchmark."],
    ["Target and metadata","normal → 0; all other attack names → 1. Original attack name and difficulty excluded from predictors to prevent leakage."],
    ["Constant feature","num_outbound_cmds had no variance on fit data; removed, leaving 40 base predictors."],
    ["Encoding and scaling","One-hot encode three categorical features, ignoring unseen categories; median impute and standardize numeric predictors. Fit transformers on training only."],
    ["Feature engineering","Add total_bytes = src_bytes + dst_bytes; log_total_bytes = ln(1 + total_bytes); source_byte_share = src_bytes / total_bytes (zero when total is zero)."]])
h2("Data partition and leakage controls")
p(f"After cleaning, {A['clean_development']:,} original training rows remained. A stratified 80/20 split (seed 42) created {A['fit_rows']:,} fitting and {A['validation_rows']:,} validation rows. The original {A['test_rows']:,} test records were held out. Exact predictor hashes were checked for disjointness across these partitions.")
table(["Fit (80%)","Validation (20%)","Held-out test"],[[f"{A['fit_rows']:,}",f"{A['validation_rows']:,}",f"{A['test_rows']:,}"],["Fit pipeline/model","Select model, feature set, threshold","Evaluate frozen choices"]])
p("Each candidate uses a scikit-learn Pipeline [5] so that fitted preprocessing is estimated exclusively from the fitting split. Numeric standardization is important for Logistic Regression; tree-based classifiers do not require scaling, but the same consistent pipeline was used for comparability. Original test feature vectors were used only for duplicate audit, not training or parameter tuning.")
page()
h("4. Exploratory data analysis")
p(f"EDA used fitting records only. The class distribution is reasonably balanced ({A['fit_class']['0']:,} normal and {A['fit_class']['1']:,} attacks), avoiding an obvious majority-only baseline. This does not eliminate imbalance among distinct attack types.")
pic("class_distribution",3.95,"Figure 1. Training label distribution.")
pic("histograms",6.45,"Figure 2. Log-transformed byte distributions by class.")
p("Traffic counts are heavily right-skewed and contain many zeros. Normal records have median source and destination bytes of 233 and 380, while attack records have zero medians for both. The log transform reveals the shape without letting extreme values dominate. These differences motivate traffic-volume features, although both categories can contain zero-byte records.")
page()
h("4.1 Feature patterns and correlations")
pic("boxplot",4.5,"Figure 3. Log-transformed source bytes, by class.")
pic("scatter",5.1,"Figure 4. Source/destination byte scatter plot.")
p("The box plot highlights the difference in typical source traffic and the presence of extreme observations. The scatter plot shows overlapping classes rather than a perfectly separable single feature pair. Median count is 4 for normal versus 139 for attacks; median serror_rate is 0 versus 1, and median same_srv_rate is 1 versus 0.08. These patterns suggest several complementary predictors.")
page()
h("4.2 Correlation analysis and model building")
pic("correlation",6.2,"Figure 5. Spearman correlation heatmap of selected features and binary label.")
p("The heatmap shows monotonic associations in the fitting records, including strong differences in error-rate and connection/service patterns. Related error-rate features may be redundant; correlations are descriptive, not proof of causation.")
h2("5. Model building")
p("Logistic Regression provides an interpretable linear baseline; Decision Tree learns nonlinear thresholds and interactions; Random Forest averages multiple randomized decision trees to reduce sensitivity to a single tree [5]. All produce scores for the attack class. The three algorithms were chosen to compare model complexity and generalization, not merely to maximize training accuracy.")
page()
h("5.1 Feature engineering and parameter experiments")
p("Nine candidates were fitted. Each algorithm first compared base features with three engineered features under fixed baseline hyperparameters. Its better representation was then evaluated using one alternative hyperparameter configuration. Model and representation selection used validation macro F1; the held-out test labels were not used for selection.")
table(["Model","Features","Configuration","Validation macro F1"],[[r.model,r.representation,r.config,f"{r.macro_f1:.4f}"] for r in V.itertuples()])
table(["Classifier","Baseline","Alternative"],[["Logistic Regression","C = 1.0","C = 0.1"],["Decision Tree","depth = 12","depth = 20"],["Random Forest","60 trees, depth = 14","100 trees, depth = 22"]])
p("Feature engineering improved the baseline Logistic Regression and Random Forest results but slightly reduced Decision Tree validation macro F1. The alternative tree depth improved Decision Tree; the alternative forest setting improved Random Forest. Stronger regularization (C = 0.1) reduced Logistic Regression performance. The small grid is a controlled comparison rather than exhaustive optimization.")
p(f"The highest validation macro F1 was {S['validation_macro_f1']:.4f} for Random Forest with engineered features, 100 trees and maximum depth 22. A threshold sweep of attack scores on validation selected {S['threshold']:.2f}, by maximizing macro F1 with ties resolved toward 0.50. This model and threshold were frozen for the held-out evaluation.")
page()
h("6. Evaluation and model comparison")
p("Metrics use attack as the positive class: accuracy = (TP + TN)/N, precision = TP/(TP + FP), recall = TP/(TP + FN), F1 = 2 × precision × recall/(precision + recall), FPR = FP/(FP + TN), and FNR = FN/(FN + TP). Macro F1 averages the two class-specific F1 values; ROC AUC measures discrimination across thresholds.")
table(["Model","Accuracy","Precision","Recall","Attack F1","Macro F1","FPR","AUC"],[[r.model,pct(r.accuracy),pct(r.precision),pct(r.recall),f"{r.f1:.3f}",f"{r.macro_f1:.3f}",pct(r.fpr),f"{r.roc_auc:.3f}"] for r in T.itertuples()])
cap("Table. Held-out results at threshold 0.50; each model configuration selected on validation.")
pic("model_comparison",6.15,"Figure 6. Comparison of held-out classification metrics.")
p(f"Decision Tree has the best observed test macro F1 ({T.macro_f1.max():.4f}) and test recall ({pct(T.loc[T.model=='Decision Tree','recall'].iloc[0])}). Random Forest has the highest test precision, lowest FPR and highest ROC AUC ({M['roc_auc']:.4f}). The validation-selected Random Forest is retained, not replaced after seeing test labels. For applications prioritizing fewer missed attacks, Decision Tree is a promising baseline for future validation on new data.")
p("The validation-to-test gap indicates that performance on a random development split should not be treated as representative of new attack behavior.")
page()
h("6.1 Confusion matrices and operating threshold")
pic("confusion_matrices",6.45,"Figure 7. Three held-out confusion matrices (threshold 0.50).")
table(["Actual / predicted","Normal","Attack"],[["Normal",f"{M['tn']:,}",f"{M['fp']:,}"],["Attack",f"{M['fn']:,}",f"{M['tp']:,}"]])
p(f"The selected model detected {M['tp']:,} attacks and missed {M['fn']:,}. It falsely flagged {M['fp']:,} of 9,711 normal connections. Although precision was {pct(M['precision'])}, the false-negative rate ({pct(M['fnr'])}) is substantial.")
pic("threshold",5.85,"Figure 8. Validation threshold sweep (selected threshold = 0.50).")
p("Threshold selection did not change the default 0.50 operating point. In a different deployment, a lower threshold may increase sensitivity at the cost of more false alerts; the trade-off should be chosen with independent validation and explicit operational costs.")
page()
h("6.2 Discrimination and feature importance")
pic("curves",6.45,"Figure 9. Held-out ROC and precision–recall curves.")
pic("importance",5.6,"Figure 10. Validation permutation importance, mean macro-F1 decrease.")
p("Random Forest has the strongest ranking performance, even though its fixed-threshold recall is lower than Decision Tree. Permutation importance was computed on 2,200 validation records with three repeats; service, dst_host_same_src_port_rate and byte-volume predictors ranked highly. Correlated features can share importance, so the small decreases cannot establish causal effects.")
page()
h("7. Conclusion and limitations")
p(f"The project implemented a reproducible NSL-KDD binary intrusion-detection workflow. Its validation-selected Random Forest achieved {pct(M['accuracy'])} held-out accuracy, {pct(M['precision'])} attack precision, {pct(M['recall'])} recall and {pct(M['fpr'])} false-positive rate. Decision Tree produced higher held-out macro F1, making it an important comparator. The results show that high validation performance alone is insufficient, particularly when test data includes attack types absent in development.")
p("NSL-KDD is a legacy simulated benchmark. The attack-name shift, fixed development split and small hyperparameter grid limit generalization, and class-conditional scores are not calibrated probabilities. Some test attack types show low detection: for example, guess_passwd had 0 of 1,231 detected and mscan had 531 of 996 detected under the selected configuration. A modern, independently collected dataset, repeated validation and cost-sensitive threshold selection are recommended future work. The model is not approved for operational security use.")
h2("Reproducibility and demonstration")
p("The private repository contains a modular Python implementation, exact package versions, a checked dataset download script, an executed notebook with output cells, metrics and figures, the saved trained pipeline, automated tests and an offline Streamlit CSV demonstration. Running python -m src.train reconstructs the experiment; python -m unittest discover -s tests -v checks schema, leakage, metrics and inference. The dashboard demonstrates predictions without monitoring live traffic.")
h("References")
for text in [
    "[1] Canadian Institute for Cybersecurity, University of New Brunswick. ISCX NSL-KDD dataset 2009. https://www.unb.ca/cic/datasets/nsl.html",
    "[2] M. Tavallaee, E. Bagheri, W. Lu, and A. A. Ghorbani, “A detailed analysis of the KDD CUP 99 data set,” 2009 IEEE Symposium on Computational Intelligence for Security and Defense Applications, 2009. doi:10.1109/CISDA.2009.5356528.",
    "[3] Jehuty4949, NSL_KDD dataset mirror (KDDTrain+.txt and KDDTest+.txt). https://github.com/Jehuty4949/NSL_KDD",
    "[4] Hassan Amin, NSL-KDD Dataset, Kaggle (course-suggested alternative). https://www.kaggle.com/datasets/hassanamin/nslkdd",
    "[5] F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011. https://jmlr.org/papers/v12/pedregosa11a.html"
]:p(text)
doc.save(ROOT/"docs/NetGuard_ML_Report.docx")
