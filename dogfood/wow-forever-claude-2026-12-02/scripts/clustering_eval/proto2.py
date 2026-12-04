"""Prototype B: suppress only batch-ubiquitous leading bigrams in the phrase link."""
import itertools, json, sys
from collections import Counter
from pathlib import Path
from howldream import discovery as D
from proto import E, M, score

def cluster(texts, frac, min_n=8):
    n = len(texts)
    phr8 = [D.leading_phrases(t, 8) for t in texts]
    df = Counter(p for ps in (D.leading_phrases(t) for t in texts) for p in ps)
    common = {p for p, c in df.items() if n >= min_n and c >= max(3, frac * n)} if frac else set()
    toks = [D.concept_tokens(t) for t in texts]
    def sim(i, j):
        l, r = toks[i], toks[j]; sh = l & r
        jac = len(sh) / len(l | r) if l | r else 0.0
        cont = len(sh) / min(len(l), len(r)) if l and r and min(len(l), len(r)) >= 4 else 0.0
        sp = (phr8[i] & phr8[j]) - common; pw = {w for p in sp for w in p}; extra = len(sh - pw)
        link = bool(sp) and extra >= 2 and (len(sp) >= 2 or jac >= 0.18)
        return max(jac, 0.5 if (link or cont >= 0.8) else 0.0)
    reps, assign = [], []
    for i in range(n):
        best = max(((sim(i, r), k) for k, r in enumerate(reps)), default=None)
        if best and best[0] >= 0.5: assign.append(best[1])
        else: reps.append(i); assign.append(len(reps) - 1)
    return assign, common

if __name__ == "__main__":
    h1 = E.labeled_units(M)
    sets = {"mission1_curator": ([u["text"] for u in h1], [u["concept"] for u in h1])}
    pb = M / "phase_b/phase_b_classification.json"
    if pb.exists():
        cl = json.loads(pb.read_text()); g = {u["unit_id"]: u["concept_group"] for u in cl["units"] if u["concept_group"] != "META-NONE"}
        units = json.loads((M / "phase_b/phase_a_units.json").read_text())["units"]
        sets["claude_phase_a"] = ([u["text"] for u in units if u["unit_id"] in g], [g[u["unit_id"]] for u in units if u["unit_id"] in g])
    for name, (texts, labels) in sets.items():
        for frac in (None, 0.5, 0.4, 0.3, 0.2):
            a, common = cluster(texts, frac)
            print(name, len(texts), "frac", frac, score(labels, a), sorted(common)[:6])
