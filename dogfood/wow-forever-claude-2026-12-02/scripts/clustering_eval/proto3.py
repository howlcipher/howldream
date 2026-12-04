import json
from howldream import discovery as D
from proto import E, M, score
def mk(t):
    def sim(a, b):
        l, r = D.concept_tokens(a), D.concept_tokens(b); sh = l & r
        jac = len(sh) / len(l | r) if l | r else 0.0
        cont = len(sh) / min(len(l), len(r)) if l and r and min(len(l), len(r)) >= 4 else 0.0
        sp = D.leading_phrases(a, 8) & D.leading_phrases(b, 8); pw = {w for p in sp for w in p}
        link = bool(sp) and len(sh - pw) >= 2 and jac >= t
        return max(jac, 0.5 if (link or cont >= 0.8) else 0.0)
    return sim
def cluster(texts, sim):
    reps, assign = [], []
    for i, t in enumerate(texts):
        best = max(((sim(t, texts[r]), k) for k, r in enumerate(reps)), default=None)
        if best and best[0] >= 0.5: assign.append(best[1])
        else: reps.append(i); assign.append(len(reps) - 1)
    return assign
h1 = E.labeled_units(M)
cl = json.loads((M / "phase_b/phase_b_classification.json").read_text())
g = {u["unit_id"]: u["concept_group"] for u in cl["units"] if u["concept_group"] != "META-NONE"}
units = [u for u in json.loads((M / "phase_b/phase_a_units.json").read_text())["units"] if u["unit_id"] in g]
sets = {"mission1": ([u["text"] for u in h1], [u["concept"] for u in h1]), "claude": ([u["text"] for u in units], [g[u["unit_id"]] for u in units])}
for name, (texts, labels) in sets.items():
    print(name, "current", score(labels, cluster(texts, D.similarity)))
    for t in (0.18, 0.22, 0.25, 0.28, 0.3, 0.35):
        print(name, "jac>=", t, score(labels, cluster(texts, mk(t))))
