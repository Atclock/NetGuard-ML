// Academic monochrome presentation. Run with the Artifact Tool bundled runtime.
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const {Presentation,PresentationFile,FileBlob}=await import(process.env.ARTIFACT_TOOL_MODULE||'@oai/artifact-tool');
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const out=process.env.SLIDE_RENDER_DIR||'/tmp/netguard_slides_revision';
await fs.mkdir(out,{recursive:true});
const deck=Presentation.create({slideSize:{width:1280,height:720}});
const BLACK='#000000',WHITE='#FFFFFF',GRAY='#505050';
const empty={style:'solid',fill:'none',width:0};
let id=0;
function text(sl,value,x,y,w,h,pt=20,{bold=false,align='left',italic=false,name='Text',color=BLACK}={}){
 const obj=sl.shapes.add({name:name+' '+(++id),geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:empty});
 obj.text=value;
 obj.text.style={typeface:'Arial',fontSize:pt+'pt',bold,italic,color,alignment:align,verticalAlignment:'middle',wrap:'square',insets:0};
 return obj;
}
function rule(sl,x,y,w,h=1){sl.shapes.add({name:'Rule '+(++id),geometry:'rect',position:{left:x,top:y,width:w,height:h},fill:BLACK,line:empty});}
function slide(title,notes,source=''){
 const sl=deck.slides.add();sl.background.fill=WHITE;
 text(sl,title,72,42,1136,75,32,{bold:true,name:'Title'});
 rule(sl,72,665,1136,1);
 if(source)text(sl,source,72,672,1040,30,10.5,{color:GRAY,name:'Source'});
 else text(sl,'CE477 Machine Learning Basics',72,672,1040,30,10.5,{color:GRAY,name:'Source'});
 text(sl,String(deck.slides.items.length),1144,672,64,30,10.5,{align:'right',color:GRAY,name:'Slide number'});
 sl.speakerNotes.text=notes;
 return sl;
}
function sub(sl,t,x,y,w=1136,h=48){text(sl,t,x,y,w,h,20,{bold:true,name:'Section heading'});}
function para(sl,t,x,y,w,h,pt=19.5){text(sl,t,x,y,w,h,pt);}
function bullet(sl,t,x,y,w,pt=20,h=56){
 text(sl,'•  '+t,x,y,w,h,pt);
}
async function image(sl,file,x,y,w,h){
 let bytes=await fs.readFile(path.join(root,'docs','figures_bw',file+'.png'));
 sl.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/png',alt:file,fit:'contain',position:{left:x,top:y,width:w,height:h}});
}
function table(sl,values,widths,x,y,rowh=65,pt=16.5,boldCells=[]){
 let w=widths.reduce((a,b)=>a+b,0), rows=values.length,col=values[0].length;
 const t=sl.tables.add({rows,columns:col,left:x,top:y,width:w,height:rowh*rows,columnWidths:widths,values});
 t.styleOptions={headerRow:false,bandedRows:false,bandedColumns:false,firstColumn:false,lastColumn:false,totalRow:false};
 t.borders.assign({style:'solid',fill:BLACK,width:0.85});
 for(let r=0;r<rows;r++){
   t.rows[r].height=rowh;
   for(let c=0;c<col;c++){
     const cell=t.getCell(r,c);cell.fill=WHITE;
     cell.text.style={typeface:'Arial',fontSize:pt+'pt',bold:r===0||boldCells.some(([rr,cc])=>rr===r&&cc===c),color:BLACK,alignment:c===0?'left':'center',verticalAlignment:'middle'};
   }
 }
 return t;
}
// 1
{
 const s=deck.slides.add();s.background.fill=WHITE;
 text(s,'German Jordanian University',75,55,1130,46,21,{bold:true,align:'center'});
 text(s,'CE477 Machine Learning Basics',75,108,1130,40,18,{align:'center'});
 text(s,'NetGuard ML',72,190,1136,88,45,{bold:true,align:'center',name:'Title'});
 text(s,'Machine Learning for Network Intrusion Detection',72,284,1136,55,25,{align:'center',name:'Subtitle'});
 text(s,'NSL-KDD benchmark study',75,346,1130,40,19,{align:'center'});
 rule(s,370,411,540,1);
 text(s,'Yousef Talat AbuZanoneh     20231502036\nAhmad Hamdan     20231502027\nYousef Mustafa     20239502126',150,441,980,119,19,{align:'center'});
 text(s,'December 2026',75,586,1130,37,15,{align:'center',italic:true});
 s.speakerNotes.text=['Introduce the three team members, then explain that this is an offline binary classification study based on course project idea 19.'];
}
// 2
{
 const s=slide('Problem definition',['The objective is to recognize malicious connection records while avoiding false alarms. Explain how missed attacks and false alerts affect different aspects of an intrusion detector. A model score is compared with a threshold of 0.5.']);
 sub(s,'Objective',72,139,1136);
 para(s,'Train a supervised model that classifies a network connection as normal or malicious.',72,193,1060,79,23);
 sub(s,'Input',72,309,350);sub(s,'Output',465,309,350);sub(s,'Evaluation',850,309,358);
 rule(s,72,360,345);rule(s,465,360,335);rule(s,850,360,358);
 para(s,'Connection statistics\nTraffic volume\nProtocol and service',72,380,350,148,20);
 para(s,'0 = Normal\n1 = Attack',465,380,350,115,20);
 para(s,'Accuracy, precision, recall and F1-score',850,380,358,138,20);
 para(s,'The experiment evaluates historic records rather than monitoring live network traffic.',72,575,1136,62,18);
}
// 3
{
 const s=slide('Dataset: NSL-KDD',['Source: the Canadian Institute for Cybersecurity at the University of New Brunswick. The course suggested the Kaggle version; the actual full train and test files came from the documented GitHub mirror. Each raw row has 41 predictors, attack name and difficulty. The test partition has 17 attack names absent from cleaned development.'],'Source: UNB Canadian Institute for Cybersecurity; Tavallaee et al. (2009)');
 table(s,[['Original file','Records','Normal','Attack'],['KDDTrain+.txt','125,973','67,343','58,630'],['KDDTest+.txt','22,544','9,711','12,833']],[425,237,237,237],72,145,70,19);
 bullet(s,'41 input features: 38 numerical and 3 categorical.',72,386,1136,20,60);
 bullet(s,'Attack names become a binary label; the difficulty score is excluded.',72,452,1136,20,60);
 bullet(s,'17 attack names appear only in the test partition.',72,518,1136,20,60);
}
// 4
{
 const s=slide('Data preprocessing',['The raw files contained no missing fields or fully identical rows. Development cleaning removed 658 vectors overlapping the test predictors, 6 contradictory-label rows and 9 duplicate predictor/label vectors. No test labels informed these decisions. Numerical scaling was fitted on the training partition.']);
 table(s,[['Operation','Method'],['Missing values','Check all fields; median and mode imputers'],['Duplicate records','Remove 658 overlapping, 6 conflicting and 9 repeated records'],['Labeling and encoding','Normal = 0, attack = 1; one-hot encode categories'],['Scaling and constant feature','Standardize numerical data; remove num_outbound_cmds']],[340,796],72,140,62,16.5);
 sub(s,'Data split after cleaning',72,474,1136,44);
 table(s,[['Fit (80%)','Validation (20%)','Original test'],['100,240','25,060','22,544']],[379,379,378],72,527,58,17);
}
// 5
{
 const s=slide('Exploratory data analysis',['The training partition has 53,784 normal records and 46,456 attack records. Histograms use log(1 + bytes) to display heavily skewed byte values. The normal median source and destination byte counts are 233 and 380, while both medians are zero among attacks. The box plot and scatter plot in the report also show overlap.'],'Source: fitting partition, 100,240 records; Python analysis');
 await image(s,'histograms',72,135,1136,345);
 para(s,'Median transferred bytes',72,487,1136,38,20);
 table(s,[['Class','Source bytes','Destination bytes'],['Normal','233','380'],['Attack','0','0']],[382,377,377],72,530,33,15.5);
}
// 6
{
 const s=slide('Correlation and feature engineering',['A negative correlation describes an association with the attack class, not a causal effect. Base feature count is 40 after removing the constant column; engineered count is 43 before one-hot encoding. Test whether new features improve validation macro F1.'],'Source: Spearman correlation, fitting partition');
 await image(s,'correlation',55,130,640,507);
 sub(s,'Three derived features',735,150,473,48);
 para(s,'Total bytes\nSource bytes + destination bytes',735,212,473,87,19);
 para(s,'Log total bytes\nln(1 + total bytes)',735,310,473,87,19);
 para(s,'Source byte share\nSource bytes / total bytes\n(0 if total bytes = 0)',735,408,473,112,19);
 para(s,'40 base features vs. 43 engineered features',735,545,473,77,18);
}
// 7
{
 const s=slide('Classification models and tuning',['Logistic Regression is a linear baseline. Decision Tree learns nonlinear partitions. Random Forest combines multiple trees to reduce dependence on any single tree. Compare base and engineered under the baseline; tune the better feature set once, for nine candidate fits. C was 1 then 0.1, tree depth 12 then 20, forest 60 trees/depth 14 then 100/depth 22.']);
 table(s,[['Classifier','Why it was used','Parameters tested'],['Logistic Regression','Linear baseline','C = 1.0 or 0.1'],['Decision Tree','Nonlinear rules','Depth 12 or 20'],['Random Forest','Ensemble of trees','60 / depth 14 or 100 / depth 22']],[330,350,456],72,143,65,16.5);
 sub(s,'Validation macro F1',72,428,1136,43);
 table(s,[['Classifier','Base','Engineered','Alternative'],['Logistic Regression','0.9720','0.9769','0.9747'],['Decision Tree','0.9970','0.9968','0.9978'],['Random Forest','0.9979','0.9983','0.9988']],[356,260,260,260],72,480,41,16.5,[[3,3]]);
}
// 8
{
 const s=slide('Held-out test results',['All three selected configurations are evaluated on the original 22,544 test records at threshold 0.50. Precision and recall refer to the attack class. F1 is the harmonic mean of precision and recall; macro F1 averages both classes. Decision Tree has best observed test accuracy and macro F1, Random Forest has highest attack precision.'],'Source: results/test_metrics.csv, test set n = 22,544');
 table(s,[['Classifier','Accuracy','Precision','Recall','Attack F1','Macro F1'],['Logistic Regression','75.41%','91.94%','62.25%','0.7424','0.7536'],['Decision Tree','81.27%','92.36%','73.14%','0.8164','0.8126'],['Random Forest','78.28%','96.88%','63.90%','0.7701','0.7821']],[284,174,174,164,170,170],72,169,76,16.5,[[2,1],[2,3],[2,4],[2,5],[3,2]]);
 para(s,'Decision Tree has the highest test accuracy, recall and macro F1.',72,505,1136,63,22);
 para(s,'Random Forest has the highest attack precision (96.88%).',72,568,1136,62,20);
}
// 9
{
 const s=slide('Confusion matrix and error rates',['The selected Random Forest detects 8,200 actual attacks and misses 4,633. The 264 false positives among 9,711 normal records yield a 2.72% FPR. Decision Tree is more sensitive but produces more false alarms. All models use the original test set.'],'Source: results/test_metrics.csv, test set n = 22,544');
 sub(s,'Random Forest (threshold 0.50)',72,145,1136);
 table(s,[['Actual / predicted','Normal','Attack'],['Normal','9,447 (TN)','264 (FP)'],['Attack','4,633 (FN)','8,200 (TP)']],[365,365,406],72,202,75,19);
 sub(s,'False-positive rate',72,483,535);sub(s,'Missed attacks',665,483,543);
 para(s,'Random Forest: 2.72%\nDecision Tree: 7.99%',72,543,535,94,20);
 para(s,'Random Forest: 4,633\nDecision Tree: 3,447',665,543,543,94,20);
}
// 10
{
 const s=slide('Validation versus test performance',['The forest was selected on validation macro F1, before viewing test scores. The original test data has different distribution and 17 attack names absent from the cleaned development set. The high validation scores are not evidence of real-world readiness. The observed decline in macro F1 is consistent with distribution shift, but not proven to have a single cause.'],'Source: results/validation_experiments.csv and results/test_metrics.csv');
 await image(s,'validation_test',72,142,1136,373);
 bullet(s,'Random Forest won on validation (0.9988 macro F1).',72,530,1136,19,51);
 bullet(s,'Decision Tree had the best observed test macro F1 (0.8126).',72,583,1136,19,51);
}
// 11
{
 const s=slide('Conclusion and references',['Summarize the performance trade-off and the reason we retained the pre-selected Random Forest. Emphasize that an independent modern data set would be needed before a deployment. All team members must participate in the oral presentation.']);
 bullet(s,'Decision Tree led held-out accuracy and recall.',72,138,1136,20,60);
 bullet(s,'Random Forest gave the lowest false-positive rate and was selected before testing.',72,204,1136,20,75);
 bullet(s,'NSL-KDD is a historical benchmark; newer independent data is needed for real-world use.',72,287,1136,20,80);
 sub(s,'References',72,395,1136,42);
 para(s,'[1] University of New Brunswick, NSL-KDD dataset (unb.ca/cic/datasets/nsl.html).\n[2] Tavallaee et al., IEEE CISDA, 2009, doi:10.1109/CISDA.2009.5356528.\n[3] NSL_KDD public mirror: github.com/Jehuty4949/NSL_KDD.\n[4] Kaggle course-suggested dataset: kaggle.com/datasets/hassanamin/nslkdd.\n[5] Pedregosa et al., Scikit-learn: Machine Learning in Python, JMLR, 2011.',72,444,1136,197,15.5);
}

// Export and render the saved file.
const draft=path.join(out,'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(draft);
let reopened=await PresentationFile.importPptx(await FileBlob.load(draft));
if(reopened.slides.items.length!==11)throw new Error('Expected 11 slides');
for(let i=0;i<reopened.slides.items.length;i++){
 const blob=await reopened.export({slide:reopened.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(out,'slide-'+String(i+1).padStart(2,'0')+'.png'),new Uint8Array(await blob.arrayBuffer()));
}
await fs.copyFile(draft,path.join(root,'docs/NetGuard_ML_Presentation.pptx'));
console.log('Saved',reopened.slides.items.length,'slides');
