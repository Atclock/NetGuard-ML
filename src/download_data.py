"""Acquire the two public benchmark files and verify their recorded hashes."""
from pathlib import Path
import hashlib
import urllib.request

ROOT=Path(__file__).resolve().parents[1]
FILES={
    "KDDTrain+.txt":"1b86d2f957b33082081bba410fe129b475efebcc13c9014c3f447c8271aadf95",
    "KDDTest+.txt":"fa46b0935342616aa83b7c2578db355b6a7aaabbc492248172c7a1e8b7ab8f84",
}
def main():
    (ROOT/"data").mkdir(exist_ok=True)
    for name,expected in FILES.items():
        p=ROOT/"data"/name
        if not p.exists():
            url="https://raw.githubusercontent.com/Jehuty4949/NSL_KDD/master/"+name.replace("+","%2B")
            print("Downloading",name)
            urllib.request.urlretrieve(url,p)
        actual=hashlib.sha256(p.read_bytes()).hexdigest()
        if actual!=expected:
            raise ValueError(f"Hash mismatch for {name}: {actual}. Check source before using.")
        print(name, "SHA-256 verified")
if __name__=="__main__": main()
