"""Build the submission report using the recorded NetGuard ML experiment."""
from pathlib import Path
import json
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[1]
RES=ROOT/"results"
FIG=ROOT/"docs/figures_bw"
audit=json.loads((RES/"data_audit.json").read_text())
summary=json.loads((RES/"summary.json").read_text())
validation=pd.read_csv(RES/"validation_experiments.csv")
test=pd.read_csv(RES/"test_metrics.csv").set_index("model")
order=["Logistic Regression","Decision Tree","Random Forest"]
authors=[("Yousef Talat AbuZanoneh","20231502036"),("Ahmad Hamdan","20231502027"),("Yousef Mustafa","20239502126")]
pct=lambda x:f"{100*x:.2f}%"

doc=Document()
sec=doc.sections[0];sec.page_width=Inches(8.27);sec.page_height=Inches(11.69)
sec.left_margin=sec.right_margin=Inches(.86);sec.top_margin=Inches(.78);sec.bottom_margin=Inches(.76)
sec.header_distance=Inches(.35);sec.footer_distance=Inches(.35);sec.different_first_page_header_footer=True
for sty in doc.styles:
    if sty.type in (WD_STYLE_TYPE.PARAGRAPH,WD_STYLE_TYPE.CHARACTER):
        sty.font.name="Arial";sty.font.color.rgb=RGBColor(0,0,0)
        fonts=sty.element.get_or_add_rPr().rFonts
        if fonts is not None:
            for att in ("asciiTheme","hAnsiTheme","eastAsiaTheme","cstheme"):
                fonts.attrib.pop(qn("w:"+att),None)
            fonts.set(qn("w:ascii"),"Arial");fonts.set(qn("w:hAnsi"),"Arial")
normal=doc.styles["Normal"];normal.font.size=Pt(11)
normal.paragraph_format.line_spacing=1.12;normal.paragraph_format.space_after=Pt(6)
normal.paragraph_format.widow_control=True
for name,size in [("Title",26),("Heading 1",16),("Heading 2",12),("Heading 3",11)]:
    st=doc.styles[name];st.font.size=Pt(size);st.font.bold=True
    st.paragraph_format.space_before=Pt(12 if name!="Title" else 0)
    st.paragraph_format.space_after=Pt(6)
    st.paragraph_format.keep_with_next=True
    for border in st.element.xpath("./w:pPr/w:pBdr"):
        border.getparent().remove(border)
cap=doc.styles["Caption"];cap.font.size=Pt(9.5);cap.font.italic=False
cap.paragraph_format.space_after=Pt(5);cap.paragraph_format.space_before=Pt(1)
cap.paragraph_format.keep_with_next=False
cap.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
header=sec.header.paragraphs[0];header.alignment=WD_ALIGN_PARAGRAPH.LEFT
r=header.add_run("CE477 Machine Learning Basics");r.font.size=Pt(9);r.font.name="Arial"
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
fld=OxmlElement("w:fldSimple");fld.set(qn("w:instr"),"PAGE");footer._p.append(fld)
footer.style=doc.styles["Footer"];footer.style.font.size=Pt(9)

def p(t="",style=None):
    return doc.add_paragraph(t,style)
def h(t):return doc.add_heading(t,1)
def h2(t):return doc.add_heading(t,2)
def page():doc.add_page_break()
def center(t,size=11,bold=False,after=6):
    q=p(t);q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.space_after=Pt(after)
    for r in q.runs:r.font.size=Pt(size);r.bold=bold
    return q
def image(name,width,caption):
    q=p();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.space_after=Pt(0);q.paragraph_format.keep_with_next=True
    q.add_run().add_picture(str(FIG/(name+".png")),width=Inches(width))
    p(caption,"Caption")
def table(headers,rows,widths=None,numeric=()):
    tbl=doc.add_table(rows=1,cols=len(headers));tbl.alignment=WD_TABLE_ALIGNMENT.CENTER;tbl.autofit=False
    if widths:
        for col,w in zip(tbl.columns,widths):col.width=Inches(w)
    props=tbl._tbl.tblPr
    borders=OxmlElement("w:tblBorders")
    for side in ("top","left","bottom","right","insideH","insideV"):
        z=OxmlElement("w:"+side);z.set(qn("w:val"),"single");z.set(qn("w:sz"),"4");z.set(qn("w:color"),"000000");borders.append(z)
    props.append(borders)
    margins=OxmlElement("w:tblCellMar")
    for side,value in [("top","65"),("bottom","65"),("left","75"),("right","75")]:
        z=OxmlElement("w:"+side);z.set(qn("w:w"),value);z.set(qn("w:type"),"dxa");margins.append(z)
    props.append(margins)
    for i,row in enumerate([headers]+rows):
        cells=tbl.rows[0].cells if i==0 else tbl.add_row().cells
        if i==0:
            hdr=OxmlElement("w:tblHeader");tbl.rows[0]._tr.get_or_add_trPr().append(hdr)
        for j,(cell,value) in enumerate(zip(cells,row)):
            if widths:cell.width=Inches(widths[j])
            cell.text=str(value);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for q in cell.paragraphs:
                q.paragraph_format.space_after=Pt(0);q.paragraph_format.space_before=Pt(0);q.paragraph_format.line_spacing=1.04
                q.alignment=WD_ALIGN_PARAGRAPH.RIGHT if j in numeric else WD_ALIGN_PARAGRAPH.LEFT
                for r in q.runs:r.font.name="Arial";r.font.size=Pt(9.5);r.font.color.rgb=RGBColor(0,0,0);r.bold=(i==0)
        trpr=tbl.rows[i]._tr.get_or_add_trPr();cant=OxmlElement("w:cantSplit");trpr.append(cant)
    return tbl

doc.core_properties.title="NetGuard ML: Network Intrusion Detection"
doc.core_properties.author="; ".join(n for n,_ in authors)
doc.core_properties.subject="CE477 Machine Learning Basics course project"
center("GERMAN JORDANIAN UNIVERSITY",15,True,8)
center("School of Electrical Engineering and Information Technology",11,False,6)
center("CE477 Machine Learning Basics",13,True,42)
center("NetGuard ML",29,True,8)
center("Machine Learning for Network Intrusion Detection",17,False,9)
center("A Comparative Study Using the NSL-KDD Dataset",12,False,40)
center("Prepared by",12,True,12)
for n,i in authors:center(f"{n}    {i}",12,False,8)
center("29 December 2026",11,False,30)
q=p("Abstract");q.runs[0].bold=True;q.paragraph_format.space_after=Pt(5)
p("This project applies supervised learning to classify network connections as normal or malicious. Three classifiers were compared using the NSL-KDD benchmark: Logistic Regression, Decision Tree and Random Forest. Nine configurations were assessed on a validation set before evaluation on the supplied test set. Random Forest achieved the highest validation macro F1 (0.9988), while Decision Tree obtained the highest test accuracy (81.27%). Random Forest had the lowest false-positive rate (2.72%), but missed more attacks than Decision Tree. The results illustrate why both classification quality and generalization to new data matter in intrusion detection.")
page()

h("1. Introduction")
p("Network intrusion detection is the task of identifying suspicious activity from information about network connections. Reviewing large numbers of connection records manually is time-consuming, and a system that produces too many false alarms can distract analysts from actual attacks. Machine learning can help classify these records using patterns learned from labeled examples.")
p("The objective of this study is to compare supervised classifiers that predict whether a connection is normal (0) or an attack (1). The comparison considers accuracy, precision, recall and F1-score. A model should detect as many attacks as possible while avoiding unnecessary alerts. The work is an offline benchmark, so it does not claim to detect attacks in a live network.")
h("2. Dataset description")
p("NSL-KDD is a revised version of the KDD Cup 1999 dataset, published by the Canadian Institute for Cybersecurity at the University of New Brunswick [1, 2]. It is also the dataset suggested for project idea 19 in the course instructions. The two full files were obtained from a public mirror [3]. The course's Kaggle listing [4] is provided as an alternative dataset reference.")
table(["Original dataset","Rows","Normal","Attack"],[
["KDDTrain+.txt","125,973","67,343","58,630"],
["KDDTest+.txt","22,544","9,711","12,833"]],[2.5,1.35,1.3,1.35],(1,2,3))
p("Table 1. Original NSL-KDD partitions.","Caption")
p("Each record contains 41 input variables, an attack name and a difficulty score. The three categorical input variables are protocol type, service and flag. The remaining 38 variables are numerical and include duration, transferred bytes, connection counts and error rates. The original attack label identifies the attack type, but this study reduces it to a binary label.")
p("The test partition is kept separate from model fitting and validation. Seventeen attack names occur in the test file but are absent from the cleaned development set. This is an important difference when interpreting the final model performance.")
h2("Tools")
p("The implementation uses Python with pandas, NumPy, matplotlib and scikit-learn [5]. The executed notebook, Python modules, model file and measured results are stored in the private NetGuard-ML repository.")
page()

h("3. Data preprocessing")
p("A single preprocessing procedure was used for all classifiers. The fitting partition determines the transformations so information from the validation or test labels cannot influence model training.")
table(["Step","Action and justification"],[
["Missing values","No missing fields occurred in either raw file. Median and most-frequent imputers were still included to handle missing input in future records."],
["Duplicates","No fully identical raw rows occurred. 658 development records shared identical predictor vectors with the test file and were removed to reduce leakage. Six conflicting-label rows and nine repeated development vectors were removed."],
["Labeling","Map normal to 0 and all attack names to 1. Remove attack_name and difficulty from the predictors because they describe the target or benchmark metadata."],
["Constant feature","Remove num_outbound_cmds, which had no variation in the fitting partition. This leaves 40 base predictors."],
["Categorical encoding","One-hot encode the protocol, service and flag fields. Unknown categories are ignored rather than causing an error."],
["Scaling","Standardize numerical variables using the mean and standard deviation learned from the fitting data. Scaling is particularly relevant for Logistic Regression."]
],[1.35,5.15])
p("Table 2. Preprocessing operations.","Caption")
h2("3.1 Feature engineering")
p("Three derived traffic features were tested in addition to the original predictors. Total bytes combines traffic in both directions; a logarithm reduces the influence of extremely large values; and source share describes the proportion of bytes originating from the source.")
for t in ["total_bytes = src_bytes + dst_bytes","log_total_bytes = ln(1 + total_bytes)","source_byte_share = src_bytes / total_bytes (0 when total_bytes = 0)"]:
    q=p(t);q.paragraph_format.left_indent=Inches(.18);q.paragraph_format.space_after=Pt(3)
p("The two feature representations therefore contain 40 and 43 predictors before one-hot encoding. Their usefulness was evaluated on validation data.")
h2("3.2 Data partitioning")
table(["Fitting","Validation","Held-out test"],[["100,240","25,060","22,544"],["80% of development","20% of development","Original test file"]],[2.17,2.17,2.16],(0,1,2))
p("Table 3. Data partition after cleaning.","Caption")
p("The development set contains 125,300 records after cleaning. A stratified split with random seed 42 maintains the label proportions. Test predictors were consulted only to identify duplicate vectors, not to tune the model. Three repeated test predictor/label vectors were retained to preserve the supplied test population.")
page()

h("4. Exploratory data analysis")
p("The exploratory analysis uses the fitting partition only. It contains 53,784 normal connections (53.66%) and 46,456 attack connections (46.34%). The categories are reasonably balanced within this partition.")
image("histograms",6.45,"Figure 1. Log-transformed source and destination byte distributions by class.")
p("The attack records have many zero-byte values, while normal records show a wider spread of transferred bytes. The median source and destination values for normal traffic are 233 and 380 bytes, respectively. Both medians are zero for the attack class. The logarithmic transformation helps display the skewed values.")
image("box_scatter",6.45,"Figure 2. Source-byte box plot and source/destination byte scatter plot (6,000 fitting records).")
p("The box plot illustrates the difference in source-byte distribution between the two labels. The scatter plot shows that there is still overlap between normal and attack records. A single byte feature is therefore insufficient for reliable classification; other connection statistics are useful.")
page()

h("4.1 Correlation analysis")
image("correlation",5.95,"Figure 3. Spearman correlation of selected numerical variables and the binary label.")
p("Source and destination bytes are positively correlated (0.70). Destination bytes have a negative association with the attack label (-0.75), while connection count is positively associated with it (0.56). These patterns describe the fitting data and do not establish causation.")
h("5. Model building")
p("The problem involves labeled connections and two predefined categories, making supervised classification appropriate. Three models were selected to compare a simple linear baseline with nonlinear tree-based methods.")
table(["Classifier","Reason for selection","Parameters tested"],[
["Logistic Regression","Linear probability model; useful baseline.","C = 1.0 or 0.1"],
["Decision Tree","Can learn nonlinear rules and feature interactions.","Depth 12 or 20"],
["Random Forest","Combines multiple trees to reduce dependence on an individual tree.","60 trees / depth 14 or 100 trees / depth 22"]
],[1.44,2.65,2.41])
p("Table 4. Model choices and parameter settings.","Caption")
page()

h("5.1 Model comparison on validation data")
p("For each classifier, the base and engineered feature sets were first compared at the baseline parameter setting. The better representation then received one alternative parameter configuration. This produced nine candidate models. The selection measure was macro F1, the average of the F1-scores for the normal and attack classes.")
table(["Classifier","Base","Engineered","Alternative"],[
    [name,*[f"{validation.loc[(validation.model==name)&(validation.config=='baseline')&(validation.representation==rep),'macro_f1'].iloc[0]:.4f}" for rep in ("base","engineered")],
    f"{validation.loc[(validation.model==name)&(validation.config=='alternate'),'macro_f1'].iloc[0]:.4f}"] for name in order
],[2.45,1.35,1.35,1.35],(1,2,3))
p("Table 5. Validation macro F1 for nine candidate configurations.","Caption")
p("Random Forest with the engineered features, 100 trees and maximum depth 22 obtained the highest validation macro F1 (0.9988). A threshold sweep on validation data retained the default cutoff of 0.50. All three selected configurations were then evaluated on the supplied test set.")
h("6. Test performance")
p("Accuracy measures the proportion of all correct predictions. Attack precision is the fraction of predicted attacks that are actually attacks; recall is the fraction of actual attacks detected. Attack F1 is the harmonic mean of precision and recall. Macro F1 gives equal weight to both classes.")
table(["Classifier","Accuracy","Precision","Recall","Attack F1","Macro F1"],[
    [name,pct(test.loc[name,"accuracy"]),pct(test.loc[name,"precision"]),pct(test.loc[name,"recall"]),f"{test.loc[name,'f1']:.4f}",f"{test.loc[name,'macro_f1']:.4f}"] for name in order
],[1.67,.98,.98,.95,.97,.95],(1,2,3,4,5))
p("Table 6. Held-out classification results at a 0.50 threshold (22,544 records).","Caption")
image("validation_test",6.0,"Figure 4. Macro F1 on validation data compared with the held-out test set.")
p("Decision Tree achieved the highest observed test accuracy (81.27%), attack recall (73.14%) and macro F1 (0.8126). Random Forest obtained the highest precision (96.88%) and retained the strongest ranking ability, with ROC AUC 0.9689. Its lower test recall illustrates the difference between validation and test performance.")
page()

h("6.1 Confusion matrices and error analysis")
p("The confusion counts show why the models have different strengths. TP and TN are correctly classified attacks and normal records; FP is a normal record incorrectly flagged as malicious; FN is a missed attack.")
table(["Classifier","TN","FP","FN","TP"],[
    [name,*[f"{int(test.loc[name,c]):,}" for c in ("tn","fp","fn","tp")]] for name in order],[2.1,1.1,1.1,1.1,1.1],(1,2,3,4))
p("Table 7. Confusion-matrix counts on the held-out test set.","Caption")
p("Random Forest detected 8,200 of 12,833 attacks and incorrectly flagged 264 of 9,711 normal records. Its false-positive rate was 2.72%, compared with 7.99% for Decision Tree and 7.21% for Logistic Regression. The trade-off is that Random Forest missed 4,633 attacks, whereas Decision Tree missed 3,447.")
h("7. Conclusion")
p("Decision Tree performed best on this test set when judged by macro F1 and accuracy. Random Forest remains the selected model in the saved pipeline because it was chosen using the validation set before inspecting test labels. It also produced the fewest false alarms. Changing the chosen model after seeing the test results would turn the test set into an additional tuning set.")
p("NSL-KDD is a historical benchmark and does not represent every modern attack pattern. The substantial drop from validation to test performance is consistent with differences between the partitions, including the 17 test-only attack names. Further work should use newer independent data and investigate the appropriate detection threshold for the balance between missed attacks and false alerts.")
p("The repository also includes a saved model, additional evaluation metrics, automated checks and an optional Streamlit demonstration. These support reproducibility but do not form part of the core classification objective.")
h("References")
refs=[
"[1] Canadian Institute for Cybersecurity, University of New Brunswick. ISCX NSL-KDD dataset 2009. https://www.unb.ca/cic/datasets/nsl.html",
"[2] M. Tavallaee, E. Bagheri, W. Lu and A. A. Ghorbani, “A detailed analysis of the KDD CUP 99 data set,” IEEE CISDA, 2009. doi:10.1109/CISDA.2009.5356528.",
"[3] Jehuty4949, NSL_KDD public mirror (KDDTrain+.txt and KDDTest+.txt). https://github.com/Jehuty4949/NSL_KDD",
"[4] H. Amin, NSL-KDD Dataset, Kaggle (course-suggested listing). https://www.kaggle.com/datasets/hassanamin/nslkdd",
"[5] F. Pedregosa et al., “Scikit-learn: Machine Learning in Python,” Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011."
]
for ref in refs:
    q=p(ref);q.paragraph_format.space_after=Pt(3);q.paragraph_format.line_spacing=1.02
    for r in q.runs:r.font.size=Pt(9.5)
doc.save(ROOT/"docs/NetGuard_ML_Report.docx")
