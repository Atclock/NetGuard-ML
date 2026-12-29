// Build the editable presentation with @oai/artifact-tool in the authoring environment.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const {Presentation,PresentationFile}=await import(process.env.ARTIFACT_TOOL_MODULE || '@oai/artifact-tool');
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const out=process.env.SLIDE_RENDER_DIR || '/tmp/netguard_slides';
await fs.mkdir(out,{recursive:true});
const s=JSON.parse(await fs.readFile(path.join(root,'results/summary.json'),'utf8'));
const a=JSON.parse(await fs.readFile(path.join(root,'results/data_audit.json'),'utf8'));
const m=s.selected_threshold_test;
const pc=x=>(100*x).toFixed(2)+'%';
const deck=Presentation.create({slideSize:{width:1280,height:720}});
const C={navy:'#102F42',ink:'#17394D',teal:'#127F94',light:'#E7F2F4',white:'#FFFFFF',gray:'#516B77',line:'#CFDCE0',orange:'#B85830',pale:'#F7ECE5',green:'#2D7869'};
const no={style:'solid',fill:'none',width:0};
let serial=0;
function rect(sl,x,y,w,h,fill=C.light,line='none'){return sl.shapes.add({name:'shape-'+(++serial),geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:line==='none'?no:{style:'solid',fill:line,width:1}})}
function txt(sl,t,x,y,w,h,size=24,color=C.ink,bold=false){let sh=sl.shapes.add({name:'text-'+(++serial),geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:no});sh.text=t;sh.text.style={fontFamily:'Aptos',fontSize:size,color,bold,verticalAlignment:'middle',wrap:'square'};return sh}
function header(title,subtitle,notes){
 let sl=deck.slides.add();sl.background.fill=C.white;rect(sl,0,0,1280,12,C.teal);
 txt(sl,title,58,42,1164,64,42,C.navy,true);
 if(subtitle)txt(sl,subtitle,61,115,1158,47,21,C.gray);
 rect(sl,58,664,1164,1,C.line);txt(sl,'NETGUARD ML  /  CE477 MACHINE LEARNING BASICS',60,678,850,24,15,C.gray);txt(sl,String(deck.slides.items.length).padStart(2,'0'),1173,678,50,23,15,C.gray,true);
 sl.speakerNotes.text=notes;return sl;
}
function tag(sl,title,body,x,y,w,h,fill=C.light){
 rect(sl,x,y,w,h,fill);txt(sl,title,x+18,y+13,w-36,48,32,C.navy,true);txt(sl,body,x+18,y+64,w-36,h-72,20,C.ink);
}
async function pic(sl,name,x,y,w,h){
 let b=await fs.readFile(path.join(root,'results/figures',name+'.png'));
 sl.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:'image/png',alt:name,fit:'contain',position:{left:x,top:y,width:w,height:h}})
}
function table(sl,headers,rows,widths,x,y,rowH=56,highlight=-1){
 let yy=y;for(let i=0;i<=rows.length;i++){
  let xx=x;const row=i===0?headers:rows[i-1];let fill=i===0?C.navy:i-1===highlight?C.light:i%2===0?'#F4F7F8':C.white;
  for(let j=0;j<row.length;j++){rect(sl,xx,yy,widths[j],rowH,fill,C.line);txt(sl,String(row[j]),xx+11,yy+5,widths[j]-20,rowH-10,i===0?19:21,i===0?C.white:C.ink,i===0||i-1===highlight);xx+=widths[j]}
  yy+=rowH;
 }
}
// 1
{
 const sl=deck.slides.add();sl.background.fill=C.navy;rect(sl,0,0,16,720,C.teal);rect(sl,60,86,135,4,'#61C1CF');
 txt(sl,'NETGUARD ML',60,110,1120,98,76,C.white,true);
 txt(sl,'Binary network intrusion detection',63,225,1110,83,43,C.white,true);
 txt(sl,'Comparing supervised learning models on the NSL-KDD benchmark',66,322,1040,50,28,'#B9D5DD');
 rect(sl,66,421,1148,1,'#416174');
 txt(sl,'Yousef Talat AbuZanoneh  •  20231502036',65,456,1090,42,27,C.white,true);
 txt(sl,'German Jordanian University  |  CE477 Machine Learning Basics  |  December 2026',67,510,1110,60,22,'#B9D5DD');
 sl.speakerNotes.text='Introduce the problem as supervised classification on offline connection records, not a live network detector. The project follows course topic 19.';
}
// 2
{
 const sl=header('Balance missed attacks and false alerts','Research question: which classifier gives the strongest validation macro F1 while maintaining useful held-out recall and false-positive rate?','Explain that a positive prediction is an attack, a negative prediction is normal. Accuracy alone hides operational trade-offs. No claim is made about production intrusion prevention.');
 tag(sl,'Normal (0)','A legitimate connection',65,206,305,154);
 tag(sl,'Attack (1)','A labeled malicious connection',65,385,305,154,C.pale);
 rect(sl,449,229,345,285,C.navy);
 txt(sl,'41 raw predictors',468,255,307,58,33,C.white,true);
 txt(sl,'Connection statistics\nTraffic bytes\nService and protocol',468,325,307,147,27,'#C8E3E9');
 txt(sl,'→',388,323,57,60,42,C.teal,true);txt(sl,'→',815,323,57,60,42,C.teal,true);
 tag(sl,'Predict','Normal or attack score',893,206,323,154);
 tag(sl,'Evaluate','Recall · FPR · macro F1',893,385,323,154,C.pale);
}
// 3
{
 const sl=header('NSL-KDD supplies a challenging held-out benchmark','Public benchmark: Canadian Institute for Cybersecurity, University of New Brunswick [1,2].','The official benchmark has 41 predictors, original attack-name label and difficulty metadata. Source files downloaded from public GitHub mirror [3], not Kaggle. Course suggested Kaggle mirror [4]. The attack names differ across partitions.');
 table(sl,['Original partition','Total records','Normal','Attack'],[['KDDTrain+.txt','125,973','67,343','58,630'],['KDDTest+.txt','22,544','9,711','12,833']],[340,260,260,300],60,198,62);
 tag(sl,'43 fields','41 predictors + attack name + difficulty',60,432,360,166);
 tag(sl,'17 test-only attack names','Present in test but absent in cleaned development',455,432,360,166,C.pale);
 tag(sl,'Credible source','Official NSL-KDD documentation and paper; file hashes recorded',850,432,370,166);
}
// 4
{
 const sl=header('Cleaning and leakage controls come before training','Fit the entire preprocessing pipeline exclusively on training records.','Raw data had no missing values or full-row duplicates. Remove 658 development rows overlapping test predictors using feature hashes only, 6 conflicting-label rows and 9 same-label vectors. One constant feature removed on fit only. Test untouched apart from raw duplicate check. Stratified fixed seed 42.');
 table(sl,['Step','Decision / reason'],[['Audit','0 missing fields; 0 raw duplicates'],['Leakage','658 overlapping development vectors removed'],['Deduplicate','6 conflicting-label rows + 9 repeated vectors removed'],['Transform','Exclude metadata; remove constant; median / mode impute; one-hot + scale']],[245,915],60,178,61);
 tag(sl,'100,240 fit','80% of cleaned development',60,512,360,126);
 tag(sl,'25,060 validation','20% — select model + threshold',455,512,360,126);
 tag(sl,'22,544 test','Evaluate frozen choices',850,512,370,126,C.pale);
}
// 5
{
 const sl=header('Traffic patterns differ by class, but overlap remains','Training-only exploratory analysis: bytes are log-transformed for skew.','Normal median source/destination bytes are 233/380; attack median is zero for both. The box plot, scatter plot and correlation matrix are available in report and notebook. Correlation is not causal; engineered features test predictive value.');
 await pic(sl,'histograms',57,174,765,308);
 await pic(sl,'class_distribution',841,180,378,280);
 tag(sl,'233 / 380 bytes','Normal: median source / destination',60,505,556,119);
 tag(sl,'0 / 0 bytes','Attack: median source / destination',650,505,566,119,C.pale);
}
// 6
{
 const sl=header('Three classifiers test different learning assumptions','Same data partitions and preprocessing across all candidate models.','Logistic regression is a linear baseline; trees learn nonlinear decision rules; random forests combine multiple trees. Baseline and alternate hyperparameters are intentionally small, making the comparison tractable.');
 table(sl,['Classifier','Why use it?','Baseline → alternative'],[['Logistic regression','Linear, interpretable baseline','C = 1.0 → 0.1'],['Decision tree','Nonlinear rules and interactions','Max depth 12 → 20'],['Random forest','Ensemble reduces single-tree variance','60 trees / depth 14 → 100 / 22']],[300,420,440],60,189,74);
 tag(sl,'Base: 40 predictors','Exclude one constant feature and non-predictive metadata.',60,590-65,554,112);
 tag(sl,'Engineered: 43 predictors','Add total bytes, log1p total and source share.',646,525,570,112);
}
// 7
{
 const sl=header('Random forest wins on validation, not by test selection','Nine candidates; macro F1 on the 25,060-record validation set determines the selection.','Compare base and engineered under each baseline, then alternate configuration on its better representation. The validation results are close for trees. Random forest threshold sweep chose the default 0.50.');
 table(sl,['Model','Base baseline','Engineered baseline','Best alternate'],[['Logistic regression','0.9720','0.9769','0.9747'],['Decision tree','0.9970','0.9968','0.9978'],['Random forest','0.9979','0.9983','0.9988']],[315,250,300,295],60,188,75,2);
 tag(sl,'0.9988','Random Forest, 100 trees, depth 22, engineered features',60,520,555,116);
 tag(sl,'0.50','Selected validation attack-score threshold (same as default)',645,520,570,116);
}
// 8
{
 const sl=header('Decision tree leads test macro F1; forest leads precision','All three configurations were selected on validation. Test performance was evaluated at threshold 0.50.','The decision tree has best observed held-out macro F1 (0.8126). Random forest was selected before test and has the strongest ROC AUC and lowest FPR; it is not replaced after test. Logistic regression trails both. Explain the validation-to-test distribution gap.');
 table(sl,['Model','Accuracy','Precision','Recall','Macro F1','FPR','AUC'],[['Random forest','78.28%','96.88%','63.90%','0.7821','2.72%','0.969'],['Decision tree','81.27%','92.36%','73.14%','0.8126','7.99%','0.845'],['Logistic regression','75.41%','91.94%','62.25%','0.7536','7.21%','0.877']],[250,145,155,145,150,140,175],60,183,70,1);
 tag(sl,'Lowest false-alert rate','Forest: 2.72% of normal connections mislabeled as attacks.',60,506,554,129);
 tag(sl,'Highest attack recall','Tree: 73.14% of attacks detected (forest: 63.90%).',646,506,570,129,C.pale);
}
// 9
{
 const sl=header('The selected forest misses 4,633 test attacks','Held-out confusion matrix at the validation-selected operating point (0.50).','Accuracy 78.28%, attack recall 63.90%, attack precision 96.88%, false-negative rate 36.10%. A low false-positive rate does not compensate for missed attacks. The validation threshold sweep left the default unchanged.');
 table(sl,['Actual / predicted','Normal','Attack'],[['Normal','9,447 TN','264 FP'],['Attack','4,633 FN','8,200 TP']],[285,240,240],60,203,100,1);
 tag(sl,pc(m.recall),'Attack recall',875,203,345,140);
 tag(sl,pc(m.fpr),'False-positive rate',875,365,345,140,C.pale);
 txt(sl,'Validation threshold 0.50 → held-out evaluation; no test tuning.',64,552,1140,55,28,C.navy,true);
}
// 10
{
 const sl=header('Strong ranking, limited fixed-threshold recall','Held-out ROC/PR curves and validation permutation importance explain complementary aspects of model behavior.','Random forest ROC AUC is 0.9689 and average precision 0.9722. Permutation importance used 2,200 validation rows and 3 repeats. Service and same-source-port rate rank highest; correlated importance is not causal.');
 await pic(sl,'curves',58,182,688,375);
 await pic(sl,'importance',765,182,455,375);
 txt(sl,'AUC 0.969 (forest)  |  Service and same-source-port rate are leading validation signals.',65,580,1150,55,24,C.navy,true);
}
// 11
{
 const sl=header('Benchmark results are not deployment readiness','NetGuard ML is an offline, reproducible model comparison and demonstration.','Wrap up with the difference between validation selection and observed test performance. Show the Streamlit dashboard and executed notebook if time permits. Mention legacy benchmark and independent follow-up validation. Sources: official UNB NSL-KDD documentation; Tavallaee et al. 2009; mirror; course-recommended Kaggle listing; scikit-learn.');
 tag(sl,'What worked','Repeatable pipeline, nine candidates, held-out results, saved model, tested offline inference.',60,190,555,168);
 tag(sl,'What remains','Modern independent data, broader tuning, cost-sensitive thresholds and calibration.',645,190,575,168,C.pale);
 txt(sl,'Selected forest: 78.28% accuracy  •  96.88% precision  •  63.90% recall',62,384,1155,54,29,C.navy,true);
 txt(sl,'References',62,458,1130,31,22,C.navy,true);
 txt(sl,'[1] UNB CIC, ISCX NSL-KDD dataset 2009: unb.ca/cic/datasets/nsl.html\n[2] Tavallaee et al., CISDA 2009, doi:10.1109/CISDA.2009.5356528\n[3] github.com/Jehuty4949/NSL_KDD (download mirror)  [4] kaggle.com/datasets/hassanamin/nslkdd\n[5] Pedregosa et al., JMLR 12, 2825–2830 (2011).',63,497,1152,137,17,C.gray);
}
for(let i=0;i<deck.slides.items.length;i++){
 const slide=deck.slides.items[i];const img=await deck.export({slide,format:'png',scale:1});await fs.writeFile(path.join(out,'slide-'+String(i+1).padStart(2,'0')+'.png'),new Uint8Array(await img.arrayBuffer()));
}
const pptx=await PresentationFile.exportPptx(deck);await pptx.save(path.join(root,'docs/NetGuard_ML_Presentation.pptx'));
console.log('Saved',deck.slides.items.length,'slides');
