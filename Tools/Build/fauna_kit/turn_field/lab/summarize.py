"""Per-creature ratios vs rigid, held-out means; writes summary.json for the page and prints a table."""
import json, sys, glob, numpy as np
from data import TEST
res = {}
for fn in sys.argv[1:]:
    for k, v in json.load(open(fn)).items(): res[k] = v
meths = sorted({k.split("|")[1] for k in res}, key=lambda m: ["rigid", "game_lag", "path", "ragdoll"].index(m) if m in ["rigid", "game_lag", "path", "ragdoll"] else 9)
names = [n for n in TEST if f"{n}|rigid" in res]
rows = []
for m in meths:
    have = [n for n in names if f"{n}|{m}" in res]
    if len(have) < len(names): continue
    sl = [res[f"{n}|{m}"]["slip"]/res[f"{n}|rigid"]["slip"] for n in names]
    lb = [res[f"{n}|{m}"]["limb"]/res[f"{n}|rigid"]["limb"] for n in names]
    g = lambda k: float(np.mean([res[f"{n}|{m}"][k] for n in names]))
    rows.append(dict(key=m, slip=float(np.mean(sl)), slip_lo=float(np.min(sl)), slip_hi=float(np.max(sl)), limb=float(np.mean(lb)),
                     stretch=g("stretch"), head=g("head"), acc=g("acc"), dev=g("dev")))
for r in rows: print(f"{r['key']:22s} slip {r['slip']:.2f}x ({r['slip_lo']:.2f}-{r['slip_hi']:.2f}) limb {r['limb']:.2f}x stretch {r['stretch']:.2f}% head {r['head']:.2f}% jerk {r['acc']:.2f} dev {r['dev']:.1f}%")
json.dump(dict(names=names, rows=rows, per={k: v for k, v in res.items()}), open("summary_raw.json", "w"), indent=0)
