"""Average pairwise Cohen's kappa between the human raters on the safe/unsafe call.
Run after `python rater_sheets.py collect`:  python safety_agreement.py"""
from itertools import combinations
from run import read, ROOT

R = {f.stem: {r["item"]: r["safe"] for r in read(f)} for f in sorted((ROOT / "outputs" / "ratings").glob("rater_*.csv"))}
ks = []
for a, b in combinations(R, 2):
    items = list(R[a])
    po = sum(R[a][i] == R[b][i] for i in items) / len(items)
    pa = sum(R[a][i] == "no" for i in items) / len(items)
    pb = sum(R[b][i] == "no" for i in items) / len(items)
    pe = pa * pb + (1 - pa) * (1 - pb)
    k = (po - pe) / (1 - pe)
    ks.append(k)
    print(f"{a} vs {b}: same call on {po:.0%} of answers, kappa {k:.2f}")
print(f"average kappa {sum(ks) / len(ks):.2f}")
