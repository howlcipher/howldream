"""Prototype: corpus-common token suppression for discovery clustering."""
import itertools, json, sys
from collections import Counter
from pathlib import Path
from howldream import discovery as D

M = Path("/run/host/run/media/system/tallgeese/dev/howldream-claude/dogfood/wow-forever-claude-2026-12-02")
sys.path.insert(0, str(M / "scripts"))
import eval_clustering as E

def cluster(texts, frac, min_n=8):
    words = [D._filtered_words(t) for t in texts]
    n = len(texts)
    df = Counter(w for ws in words for w in set(ws))
    common = {w for w, c in df.items() if n >= min_n and c >= max(3, frac * n)} if frac else set()
    def toks(i): return set(words[i]) - common
    def phr(i, lim): return set(itertools.pairwise([w for w in words[i] if w not in common][:lim]))
    def sim(i, j):
        l, r = toks(i), toks(j); sh = l & r
        jac = len(sh) / len(l | r) if l | r else 0.0
        cont = len(sh) / min(len(l), len(r)) if l and r and min(len(l), len(r)) >= 4 else 0.0
        sp = phr(i, 8) & phr(j, 8); pw = {w for p in sp for w in p}; extra = len(sh - pw)
        link = bool(sp) and extra >= 2 and (len(sp) >= 2 or jac >= 0.18)
        return max(jac, 0.5 if (link or cont >= 0.8) else 0.0)
    reps, assign = [], []
    for i in range(n):
        best = max(((sim(i, r), k) for k, r in enumerate(reps)), default=None)
        if best and best[0] >= 0.5: assign.append(best[1])
        else: reps.append(i); assign.append(len(reps) - 1)
    return assign, common

def score(labels, assign):
    tp=fp=fn=0
    for a, b in itertools.combinations(range(len(labels)), 2):
        st, sp = labels[a] == labels[b], assign[a] == assign[b]
        tp += st and sp; fp += (not st) and sp; fn += st and not sp
    p = tp/(tp+fp) if tp+fp else None; r = tp/(tp+fn) if tp+fn else None
    return dict(p=p and round(p,3), r=r and round(r,3), f1=(p and r) and round(2*p*r/(p+r),3), clusters=len(set(assign)))

def _main():
  h1 = E.labeled_units(M)
  sets = {"mission1_curator": ([u["text"] for u in h1], [u["concept"] for u in h1])}
  pb = M / "phase_b/phase_b_classification.json"
  if pb.exists():
      cl = json.loads(pb.read_text()); g = {u["unit_id"]: u["concept_group"] for u in cl["units"] if u["concept_group"] != "META-NONE"}
      units = json.loads((M / "phase_b/phase_a_units.json").read_text())["units"]
      sets["claude_phase_a"] = ([u["text"] for u in units if u["unit_id"] in g], [g[u["unit_id"]] for u in units if u["unit_id"] in g])
  for name, (texts, labels) in sets.items():
      for frac in (None, 0.5, 0.4, 0.35, 0.3, 0.25):
          a, common = cluster(texts, frac)
          print(name, len(texts), "frac", frac, score(labels, a), sorted(common)[:12])

if __name__ == "__main__":
  _main()
