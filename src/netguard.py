"""Reproducible, offline NSL-KDD binary intrusion detection experiment."""
from pathlib import Path
import hashlib
import json
import time
import platform
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
    f1_score, confusion_matrix, roc_auc_score, average_precision_score,
    roc_curve, precision_recall_curve)
from sklearn.inspection import permutation_importance
import joblib

SEED = 42
FEATURES = """duration protocol_type service flag src_bytes dst_bytes land wrong_fragment urgent hot num_failed_logins logged_in num_compromised root_shell su_attempted num_root num_file_creations num_shells num_access_files num_outbound_cmds is_host_login is_guest_login count srv_count serror_rate srv_serror_rate rerror_rate srv_rerror_rate same_srv_rate diff_srv_rate srv_diff_host_rate dst_host_count dst_host_srv_count dst_host_same_srv_rate dst_host_diff_srv_rate dst_host_same_src_port_rate dst_host_srv_diff_host_rate dst_host_serror_rate dst_host_srv_serror_rate dst_host_rerror_rate dst_host_srv_rerror_rate""".split()
CATEGORIES = ["protocol_type", "service", "flag"]
COLUMNS = FEATURES + ["attack_name", "difficulty"]
ENGINEERED = ["total_bytes", "log_total_bytes", "source_byte_share"]
MODEL_ORDER = ["Logistic Regression", "Decision Tree", "Random Forest"]
BASELINE = {"Logistic Regression": {"C": 1.0}, "Decision Tree": {"max_depth": 12},
            "Random Forest": {"max_depth": 14, "n_estimators": 60}}
TUNED = {"Logistic Regression": {"C": 0.1}, "Decision Tree": {"max_depth": 20},
         "Random Forest": {"max_depth": 22, "n_estimators": 100}}

def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def load(path):
    data = pd.read_csv(path, header=None, names=COLUMNS)
    if data.shape[1] != 43:
        raise ValueError("Expected NSL-KDD 43-column source file")
    data["attack_name"] = data["attack_name"].astype("string").str.strip().str.rstrip(".")
    for c in CATEGORIES:
        data[c] = data[c].astype("object")
    data["label"] = (data["attack_name"] != "normal").astype(int)
    return data

def prepare(root):
    root = Path(root)
    train_path = root/"data/KDDTrain+.txt"
    test_path = root/"data/KDDTest+.txt"
    train, test = load(train_path), load(test_path)
    audit = {"train_raw":len(train), "test_raw":len(test),
             "train_missing":int(train[COLUMNS].isna().sum().sum()),
             "test_missing":int(test[COLUMNS].isna().sum().sum()),
             "train_duplicates_raw":int(train[COLUMNS].duplicated().sum()),
             "test_duplicates_raw":int(test[COLUMNS].duplicated().sum()),
             "train_sha256":file_hash(train_path), "test_sha256":file_hash(test_path),
             "train_class_raw":train.label.value_counts().sort_index().to_dict(),
             "test_class_raw":test.label.value_counts().sort_index().to_dict()}
    # Raw duplicate removal, then identify leakage using only the 41 predictors.
    train = train.drop_duplicates(subset=COLUMNS).copy()
    test = test.drop_duplicates(subset=COLUMNS).copy()
    train = train.dropna(subset=["attack_name"])
    test = test.dropna(subset=["attack_name"])
    # No test labels are consulted for overlap filtering; test predictors identify
    # exact duplicate vectors, which are removed from development data only.
    th = pd.util.hash_pandas_object(train[FEATURES], index=False)
    vh = pd.util.hash_pandas_object(test[FEATURES], index=False)
    audit["cross_split_train_overlap"] = int(th.isin(vh).sum())
    audit["cross_split_test_overlap"] = int(vh.isin(th).sum())
    train = train.loc[~th.isin(vh)].copy()
    # Remove predictor patterns carrying contradictory binary labels.
    h = pd.util.hash_pandas_object(train[FEATURES], index=False)
    audit_frame = pd.DataFrame({"feature_hash":h, "label":train.label})
    conflicts = audit_frame.groupby("feature_hash").label.nunique()
    conflict_ids = conflicts[conflicts>1].index
    audit["conflicting_train_rows_removed"] = int(h.isin(conflict_ids).sum())
    train = train.loc[~h.isin(conflict_ids)].copy()
    before = len(train)
    train = train.drop_duplicates(subset=FEATURES+["label"]).reset_index(drop=True)
    audit["duplicate_train_vectors_removed"] = before-len(train)
    audit["test_duplicate_vectors_same_label_retained"] = int(test.duplicated(subset=FEATURES+["label"]).sum())
    # All exclusion decisions are learned from development features only.
    fit, val = train_test_split(train, test_size=.2, random_state=SEED, stratify=train.label)
    const = [c for c in FEATURES if fit[c].nunique(dropna=False)<=1]
    audit["constant_features_removed"] = const
    usable = [c for c in FEATURES if c not in const]
    audit.update({"clean_development":len(train), "fit_rows":len(fit), "validation_rows":len(val),
                  "test_rows":len(test), "raw_predictor_count":len(FEATURES), "usable_predictor_count":len(usable),
                  "fit_class":fit.label.value_counts().sort_index().to_dict(),
                  "validation_class":val.label.value_counts().sort_index().to_dict(),
                  "test_class":test.label.value_counts().sort_index().to_dict(),
                  "test_only_attack_types":sorted(set(test.attack_name)-set(train.attack_name))})
    return fit.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True), usable, audit

def feature_frame(data, usable, engineered):
    x = data[usable].copy()
    if engineered:
        total = x.src_bytes.astype(float)+x.dst_bytes.astype(float)
        x["total_bytes"] = total
        x["log_total_bytes"] = np.log1p(total)
        x["source_byte_share"] = np.divide(x.src_bytes.astype(float), total,
                                          out=np.zeros(len(x),dtype=float), where=total>0)
    return x

def build_model(name, params, usable, engineered):
    columns = usable + (ENGINEERED if engineered else [])
    numeric = [c for c in columns if c not in CATEGORIES]
    transformer = ColumnTransformer([
        ("num",Pipeline([("impute",SimpleImputer(strategy="median")),("scale",StandardScaler())]),numeric),
        ("cat",Pipeline([("impute",SimpleImputer(strategy="most_frequent")),
                         ("encode",OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), CATEGORIES)
    ], remainder="drop")
    if name == "Logistic Regression":
        classifier = LogisticRegression(solver="liblinear",max_iter=500,random_state=SEED,**params)
    elif name == "Decision Tree":
        classifier = DecisionTreeClassifier(random_state=SEED,min_samples_leaf=5,**params)
    else:
        classifier = RandomForestClassifier(random_state=SEED,n_jobs=4,min_samples_leaf=2,**params)
    return Pipeline([("preprocessing", transformer), ("classifier",classifier)])

def metrics(y, scores, threshold=.5):
    pred = (np.asarray(scores)>=threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0,1]).ravel()
    return {"accuracy":accuracy_score(y,pred), "precision":precision_score(y,pred,zero_division=0),
            "recall":recall_score(y,pred,zero_division=0), "f1":f1_score(y,pred,zero_division=0),
            "macro_f1":f1_score(y,pred,average="macro",zero_division=0),
            "fpr":fp/(fp+tn), "fnr":fn/(fn+tp),
            "roc_auc":roc_auc_score(y,scores), "average_precision":average_precision_score(y,scores),
            "tn":int(tn),"fp":int(fp),"fn":int(fn),"tp":int(tp)}

def dump_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, default=lambda x: x.item() if isinstance(x,np.generic) else str(x))+"\n")

def save_fig(fig, path):
    fig.tight_layout()
    fig.savefig(path,dpi=145,bbox_inches="tight")
    plt.close(fig)

def eda(fit,root):
    """EDA restricted to the fitted development partition."""
    root=Path(root); out=root/"results/figures"; out.mkdir(parents=True,exist_ok=True)
    sns.set_theme(style="whitegrid", palette=["#167D9A","#BD6432"])
    names=fit.label.map({0:"Normal",1:"Attack"})
    fig,ax=plt.subplots(figsize=(6.4,4.1))
    names.value_counts().reindex(["Normal","Attack"]).plot.bar(ax=ax,color=["#167D9A","#BD6432"],rot=0)
    ax.set(title="Training label distribution",ylabel="Connections",xlabel="")
    for c in ax.containers: ax.bar_label(c,fmt="%d")
    save_fig(fig,out/"class_distribution.png")
    f=fit.assign(class_name=names,log_source=np.log1p(fit.src_bytes),log_destination=np.log1p(fit.dst_bytes))
    fig,axes=plt.subplots(1,2,figsize=(10,4))
    for lab,color in [("Normal","#167D9A"),("Attack","#BD6432")]:
        d=f[f.class_name==lab]
        axes[0].hist(d.log_source,bins=35,density=True,alpha=.50,color=color,label=lab)
        axes[1].hist(d.log_destination,bins=35,density=True,alpha=.50,color=color,label=lab)
    for ax,title in zip(axes,["Source bytes (log1p)","Destination bytes (log1p)"]):
        ax.set(title=title,ylabel="Density");ax.legend()
    save_fig(fig,out/"histograms.png")
    fig,ax=plt.subplots(figsize=(7,4.4))
    sns.boxplot(data=f,x="class_name",y="log_source",hue="class_name",order=["Normal","Attack"],
                palette={"Normal":"#167D9A","Attack":"#BD6432"},legend=False,ax=ax)
    ax.set(title="Source-byte distribution by class",xlabel="",ylabel="log(1 + source bytes)")
    save_fig(fig,out/"boxplot.png")
    s=f.sample(n=min(6000,len(f)),random_state=SEED)
    fig,ax=plt.subplots(figsize=(7,4.5))
    sns.scatterplot(data=s,x="log_source",y="log_destination",hue="class_name",
                    palette={"Normal":"#167D9A","Attack":"#BD6432"},s=14,alpha=.35,ax=ax)
    ax.set(title="Source vs. destination traffic (6,000 training records)",xlabel="log(1 + source bytes)",ylabel="log(1 + destination bytes)")
    save_fig(fig,out/"scatter.png")
    cols=["duration","src_bytes","dst_bytes","count","srv_count","serror_rate","same_srv_rate","dst_host_srv_count","label"]
    corr=fit[cols].corr(method="spearman")
    fig,ax=plt.subplots(figsize=(8.4,6.7))
    sns.heatmap(corr,annot=True,fmt=".2f",cmap="vlag",center=0,vmin=-1,vmax=1,ax=ax)
    ax.set(title="Spearman correlation (training partition)")
    save_fig(fig,out/"correlation.png")
    protocol=pd.crosstab(fit.protocol_type,names)
    protocol.to_csv(root/"results/protocol_counts.csv")
    corr.to_csv(root/"results/correlation.csv")
    stats=fit.groupby("label")[["src_bytes","dst_bytes","duration","count","serror_rate","same_srv_rate"]].median()
    stats.to_csv(root/"results/class_medians.csv")
    return stats,corr

def train_experiments(fit,val,test,usable,root):
    root=Path(root); (root/"models").mkdir(exist_ok=True)
    results=root/"results"; figures=results/"figures"
    rows=[]; candidates={}
    yfit=fit.label.to_numpy(); yval=val.label.to_numpy(); ytest=test.label.to_numpy()
    for name in MODEL_ORDER:
        for engineered in [False,True]:
            t=time.perf_counter()
            model=build_model(name,BASELINE[name],usable,engineered)
            model.fit(feature_frame(fit,usable,engineered),yfit)
            vscore=model.predict_proba(feature_frame(val,usable,engineered))[:,1]
            row={"model":name,"representation":"engineered" if engineered else "base",
                 "config":"baseline","params":json.dumps(BASELINE[name]),"seconds":time.perf_counter()-t,**metrics(yval,vscore)}
            rows.append(row); candidates[(name,engineered,"baseline")]=(model,vscore)
            print(name,row["representation"],"validation macro F1",round(row["macro_f1"],4),flush=True)
        # Tune only the representation which won in the controlled baseline comparison.
        best=min([r for r in rows if r["model"]==name],key=lambda r:-r["macro_f1"])
        engineered=best["representation"]=="engineered"
        t=time.perf_counter()
        model=build_model(name,TUNED[name],usable,engineered)
        model.fit(feature_frame(fit,usable,engineered),yfit)
        vscore=model.predict_proba(feature_frame(val,usable,engineered))[:,1]
        row={"model":name,"representation":best["representation"],"config":"alternate",
             "params":json.dumps(TUNED[name]),"seconds":time.perf_counter()-t,**metrics(yval,vscore)}
        rows.append(row); candidates[(name,engineered,"alternate")]=(model,vscore)
        print(name,"alternate",row["representation"],"validation macro F1",round(row["macro_f1"],4),flush=True)
    validation=pd.DataFrame(rows)
    validation.to_csv(results/"validation_experiments.csv",index=False)
    selected=validation.sort_values("macro_f1",ascending=False,kind="stable").drop_duplicates("model").copy()
    selected.to_csv(results/"selected_models.csv",index=False)
    winner=selected.iloc[0]
    name=winner.model; eng=winner.representation=="engineered"
    winner_model,winner_vscore=candidates[(name,eng,winner.config)]
    thresholds=np.unique(np.append(np.linspace(.05,.95,19),.5))
    sweep=pd.DataFrame([{"threshold":t,**metrics(yval,winner_vscore,t)} for t in thresholds])
    sweep["distance_to_default"]=(sweep.threshold-.5).abs()
    # Model and operating point are frozen before test scores are calculated.
    best_threshold=float(sweep.sort_values(["macro_f1","distance_to_default"],ascending=[False,True]).iloc[0].threshold)
    sweep.to_csv(results/"validation_threshold_sweep.csv",index=False)
    testrows=[]; curves={}
    for _,choice in selected.iterrows():
        nm=choice.model; engineered=choice.representation=="engineered"
        mdl,_=candidates[(nm,engineered,choice.config)]
        score=mdl.predict_proba(feature_frame(test,usable,engineered))[:,1]
        testrows.append({"model":nm,"representation":choice.representation,"config":choice.config,
                        "threshold":.5,"validation_macro_f1":choice.macro_f1,**metrics(ytest,score)})
        curves[nm]=score
    testdf=pd.DataFrame(testrows)
    testdf.to_csv(results/"test_metrics.csv",index=False)
    win_score=curves[name]
    policy=metrics(ytest,win_score,best_threshold)
    alternate=metrics(ytest,win_score,.5)
    predictions=pd.DataFrame({"actual":ytest,"attack_name":test.attack_name,"score":win_score,
                              "prediction":(win_score>=best_threshold).astype(int)})
    predictions.to_csv(results/"winner_predictions.csv",index=False)
    by_type=predictions[predictions.actual==1].groupby("attack_name").prediction.agg(["count","sum","mean"]).sort_values("count",ascending=False)
    by_type.rename(columns={"sum":"detected","mean":"recall"}).to_csv(results/"attack_type_recall.csv")
    # Importance on the validation set; the held-out test set is not used to rank features.
    sample=val.sample(n=min(2200,len(val)),random_state=SEED)
    imp=permutation_importance(winner_model,feature_frame(sample,usable,eng),sample.label,
                               scoring="f1_macro",n_repeats=3,random_state=SEED,n_jobs=1)
    importance=pd.DataFrame({"feature":feature_frame(sample,usable,eng).columns,
                             "importance_mean":imp.importances_mean,"importance_std":imp.importances_std}).sort_values("importance_mean",ascending=False)
    importance.to_csv(results/"feature_importance.csv",index=False)
    bundle={"model":winner_model,"usable_features":usable,"engineered":eng,"threshold":best_threshold,
            "model_name":name,"params":json.loads(winner.params),"sklearn_version":sklearn.__version__}
    joblib.dump(bundle,root/"models/netguard.joblib",compress=3)
    summary={"winner":name,"selection":"highest development validation macro F1 at threshold 0.5",
             "representation":winner.representation,"config":winner.config,"params":json.loads(winner.params),
             "validation_macro_f1":float(winner.macro_f1),"threshold":best_threshold,
             "default_test":alternate,"selected_threshold_test":policy,
             "python":platform.python_version(),"sklearn":sklearn.__version__,"seed":SEED}
    dump_json(results/"summary.json",summary)
    # Evaluation graphics use the measured test scores; the threshold plot uses validation only.
    sns.set_theme(style="whitegrid")
    fig,ax=plt.subplots(figsize=(9,4.3))
    b=testdf.set_index("model")[["precision","recall","f1","macro_f1"]]
    b.plot(kind="bar",ax=ax,color=["#167D9A","#BD6432","#507E52","#7A6495"],rot=0)
    ax.set(ylim=(0,1.04),ylabel="Score",xlabel="",title="Held-out test performance (threshold 0.50)")
    ax.legend(loc="lower left",ncol=2)
    save_fig(fig,figures/"model_comparison.png")
    fig,axes=plt.subplots(1,3,figsize=(12,4))
    for ax,(_,r) in zip(axes,testdf.iterrows()):
        cm=[[int(r.tn),int(r.fp)],[int(r.fn),int(r.tp)]]
        sns.heatmap(cm,annot=True,fmt="d",cmap="Blues",cbar=False,ax=ax,xticklabels=["Normal","Attack"],yticklabels=["Normal","Attack"])
        ax.set(title=r.model,xlabel="Predicted",ylabel="Actual")
    save_fig(fig,figures/"confusion_matrices.png")
    fig,ax=plt.subplots(figsize=(7,4.5))
    ax.plot(sweep.threshold,sweep.recall,label="Attack recall",color="#BD6432",marker="o",ms=3)
    ax.plot(sweep.threshold,sweep.fpr,label="False positive rate",color="#167D9A",marker="o",ms=3)
    ax.plot(sweep.threshold,sweep.macro_f1,label="Macro F1",color="#507E52",marker="o",ms=3)
    ax.axvline(best_threshold,ls="--",color="#555555",label=f"Selected: {best_threshold:.2f}")
    ax.set(title="Operating threshold on validation data",xlabel="Attack score threshold",ylabel="Rate",ylim=(0,1.05));ax.legend()
    save_fig(fig,figures/"threshold.png")
    fig,ax=plt.subplots(figsize=(7,4.7))
    top=importance.head(10).sort_values("importance_mean")
    ax.barh(top.feature,top.importance_mean,xerr=top.importance_std,color="#167D9A",alpha=.9)
    ax.axvline(0,color="#666",lw=.8);ax.set(title=f"{name}: validation permutation importance",xlabel="Mean macro-F1 decrease")
    save_fig(fig,figures/"importance.png")
    fig,axes=plt.subplots(1,2,figsize=(10,4.2))
    for nm,score in curves.items():
        fpr,tpr,_=roc_curve(ytest,score); p,r,_=precision_recall_curve(ytest,score)
        axes[0].plot(fpr,tpr,label=nm);axes[1].plot(r,p,label=nm)
    axes[0].plot([0,1],[0,1],color="grey",ls="--");axes[0].set(title="ROC curve",xlabel="False positive rate",ylabel="Attack recall")
    axes[1].set(title="Precision–recall curve",xlabel="Attack recall",ylabel="Attack precision")
    for ax in axes:ax.legend(fontsize=8)
    save_fig(fig,figures/"curves.png")
    return validation,selected,testdf,importance,summary
