import itertools, json
from collections import Counter
from howldream import discovery as D
from proto import M
cl = json.loads((M / "phase_b/phase_b_classification.json").read_text())
g = {u["unit_id"]: u["concept_group"] for u in cl["units"] if u["concept_group"] != "META-NONE"}
units = [u for u in json.loads((M / "phase_b/phase_a_units.json").read_text())["units"] if u["unit_id"] in g]
why = Counter(); lens = []
for a, b in itertools.combinations(units, 2):
    ta, tb = a["text"], b["text"]
    l, r = D.concept_tokens(ta), D.concept_tokens(tb); sh = l & r
    jac = len(sh) / len(l | r)
    cont = len(sh) / min(len(l), len(r)) if min(len(l), len(r)) >= 4 else 0
    sp = D.leading_phrases(ta, 8) & D.leading_phrases(tb, 8); pw = {w for p in sp for w in p}
    link = bool(sp) and len(sh - pw) >= 2 and (len(sp) >= 2 or jac >= 0.18)
    if D.similarity(ta, tb) >= 0.5:
        same = g[a["unit_id"]] == g[b["unit_id"]]
        why[(same, "jac" if jac >= 0.5 else "link" if link else "cont" if cont >= 0.8 else "?")] += 1
    lens.append(len(l))
print(why); print("avg tokens/unit", sum(lens) / len(lens))
