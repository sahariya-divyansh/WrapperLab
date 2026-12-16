"""Summarize hand-entered or independent predictions for the non-speech control deck."""
from pathlib import Path
import sys, csv
def read(p,valid):
    with p.open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=18:raise ValueError("Expected exactly 18 trials.")
    out={r["id"].strip():r["label"].strip().lower() for r in rows}
    if len(out)!=18 or not set(out.values()).issubset(valid):raise ValueError("Check trial IDs and labels. Use 67, 89, blank or unsure.")
    return out
def score(deck,pred):
    key=read(deck/"answer_key.csv",{"blank","67","89"})
    guess=read(pred,{"67","89","blank","unsure"})
    if set(key)!=set(guess):raise ValueError("IDs do not match")
    total=0
    for label in ("67","89","blank"):
        votes=[guess[t] for t in key if key[t]==label]
        if len(votes)!=6:raise ValueError("Expected six trials per category")
        n=votes.count(label);total+=n
        print(label,"correct",n,"of 6. Unsure",votes.count("unsure"))
        if label=="blank":print("False tone reports on blanks",sum(v in ["67","89"] for v in votes),"of 6.")
    print("Correct overall",total,"of 18. Uncertain answers count as misses.")
if __name__=="__main__":
    if len(sys.argv) not in (2,3):sys.exit("Usage: python score.py deck [custom_predictions.csv]")
    d=Path(sys.argv[1])
    score(d,Path(sys.argv[2]) if len(sys.argv)>2 else d/"predictions.csv")
