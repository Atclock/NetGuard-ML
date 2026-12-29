"""Offline CSV demonstration. Run: streamlit run dashboard/app.py."""
from pathlib import Path
import sys
import json
import pandas as pd
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.netguard import FEATURES, COLUMNS
from src.predict import load_bundle, predict_records

st.set_page_config(page_title="NetGuard ML",page_icon="🛡️",layout="wide")
st.title("NetGuard ML")
st.caption("Offline network connection classification · NSL-KDD research benchmark")
@st.cache_resource
def bundle(): return load_bundle(ROOT)
try:
    model=bundle()
except (FileNotFoundError,RuntimeError) as e:
    st.error(str(e))
    st.info("Run python -m src.train from the repository root first.")
    st.stop()
summary=json.loads((ROOT/"results/summary.json").read_text())
metric=summary["selected_threshold_test"]
c1,c2,c3,c4=st.columns(4)
c1.metric("Selected model",summary["winner"])
c2.metric("Held-out accuracy",f"{metric['accuracy']:.1%}")
c3.metric("Attack recall",f"{metric['recall']:.1%}")
c4.metric("False-positive rate",f"{metric['fpr']:.1%}")
st.divider()
st.subheader("Classify connection records")
st.write("Upload a CSV with the 41 named NSL-KDD predictors, or an original 43-column NSL-KDD TXT file. Labels and difficulty are excluded from inference.")
source=st.radio("Records",["Example records","Upload CSV or TXT"],horizontal=True)
records=None
if source=="Example records":
    p=ROOT/"dashboard/example_records.csv"
    records=pd.read_csv(p)
else:
    f=st.file_uploader("Connection records",type=["csv","txt"])
    if f:
        try:
            records=pd.read_csv(f,header=None,names=COLUMNS) if f.name.lower().endswith(".txt") else pd.read_csv(f)
        except Exception as e: st.error(f"Unable to read file: {e}")
if records is not None:
    if len(records)>100000:
        st.warning("Maximum upload size is 100,000 records.")
    else:
        try:
            out=predict_records(records,model)
            n=(out.prediction=="Attack").sum()
            a,b,c=st.columns(3)
            a.metric("Records",f"{len(out):,}")
            b.metric("Flagged",f"{n:,}")
            c.metric("Normal",f"{len(out)-n:,}")
            st.caption(f"Operating threshold: {model['threshold']:.2f}. Scores are not calibrated probabilities.")
            st.dataframe(pd.concat([out,records.reset_index(drop=True)],axis=1),use_container_width=True,height=360)
            st.download_button("Download predictions",out.to_csv(index=False),"netguard_predictions.csv","text/csv")
        except ValueError as e: st.error(str(e))
with st.expander("Benchmark details"):
    st.dataframe(pd.read_csv(ROOT/"results/test_metrics.csv")[["model","accuracy","precision","recall","macro_f1","fpr","roc_auc"]],use_container_width=True)
    st.image(str(ROOT/"results/figures/confusion_matrices.png")) if (ROOT/"results/figures/confusion_matrices.png").exists() else None
    st.write("This is an educational model trained on legacy benchmark data. It does not monitor live network traffic or guarantee detection of current threats.")
