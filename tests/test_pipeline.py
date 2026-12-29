import unittest
from pathlib import Path
import pandas as pd
import numpy as np
from src.netguard import prepare,FEATURES,metrics,load
from src.predict import load_bundle,predict_records
ROOT=Path(__file__).resolve().parents[1]
class TestNetGuard(unittest.TestCase):
    def test_schema_and_leakage(self):
        self.assertEqual(len(FEATURES),41)
        fit,val,test,usable,audit=prepare(ROOT)
        hashes=lambda d:set(pd.util.hash_pandas_object(d[FEATURES],index=False))
        self.assertFalse(hashes(fit)&hashes(val))
        self.assertFalse((hashes(fit)|hashes(val))&hashes(test))
        self.assertNotIn("attack_name",usable)
        self.assertNotIn("difficulty",usable)
        self.assertEqual(len(test),22544)
        self.assertEqual(len(fit)+len(val),audit["clean_development"])
    def test_metrics(self):
        m=metrics(np.array([0,0,1,1]),np.array([.1,.6,.7,.2]))
        self.assertEqual((m["tn"],m["fp"],m["fn"],m["tp"]),(1,1,1,1))
        self.assertAlmostEqual(m["fpr"],.5)
        self.assertAlmostEqual(m["fnr"],.5)
    def test_inference_reproduces_predicted_scores(self):
        data=load(ROOT/"data/KDDTest+.txt").head(20)
        bundle=load_bundle(ROOT)
        out=predict_records(data,bundle)
        expected=pd.read_csv(ROOT/"results/winner_predictions.csv").head(20)
        np.testing.assert_allclose(out.attack_score,expected.score,rtol=0,atol=1e-10)
        np.testing.assert_array_equal((out.prediction=="Attack").astype(int),expected.prediction)
    def test_input_validation(self):
        with self.assertRaises(ValueError): predict_records(pd.DataFrame({"a":[1]}),load_bundle(ROOT))
if __name__=="__main__": unittest.main()
