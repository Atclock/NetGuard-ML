"""Run the complete experiment from the repository root: python -m src.train."""
from pathlib import Path
from .netguard import prepare, eda, train_experiments, dump_json

def main():
    root=Path(__file__).resolve().parents[1]
    (root/"results/figures").mkdir(parents=True,exist_ok=True)
    fit,val,test,usable,audit=prepare(root)
    dump_json(root/"results/data_audit.json",audit)
    print(audit,flush=True)
    eda(fit,root)
    _,_,testdf,importance,summary=train_experiments(fit,val,test,usable,root)
    print(testdf.to_string(index=False),flush=True)
    print(summary,flush=True)

if __name__=="__main__":
    main()
