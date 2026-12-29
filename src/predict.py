"""Validated offline inference on tabular connection records."""
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
import sklearn
from .netguard import FEATURES, CATEGORIES, feature_frame

def load_bundle(root):
    bundle=joblib.load(Path(root)/"models/netguard.joblib")
    if bundle["sklearn_version"] != sklearn.__version__:
        raise RuntimeError(f"Model needs scikit-learn {bundle['sklearn_version']}; regenerate it in your environment.")
    return bundle

def predict_records(records, bundle):
    missing=[c for c in FEATURES if c not in records]
    if missing:
        raise ValueError("Missing predictor columns: "+", ".join(missing))
    if len(records)==0:
        raise ValueError("No records supplied.")
    clean=records[FEATURES].copy()
    for c in FEATURES:
        if c in CATEGORIES:
            clean[c]=clean[c].astype(object).where(clean[c].notna(),np.nan)
            continue
        raw=clean[c]
        value=pd.to_numeric(raw,errors="coerce")
        if (raw.notna() & value.isna()).any() or np.isinf(value.dropna()).any():
            raise ValueError(f"{c} contains a nonnumeric or infinite value.")
        if (value.dropna()<0).any():
            raise ValueError(f"{c} contains negative values.")
        clean[c]=value
    score=bundle["model"].predict_proba(feature_frame(clean,bundle["usable_features"],bundle["engineered"]))[:,1]
    out=pd.DataFrame({"attack_score":score,"prediction":np.where(score>=bundle["threshold"],"Attack","Normal")})
    return out

