"""Network vs single matrix, both shipped fields, 9 unseen bodies x 4 unseen paths, three kinds of swimming."""
import os, sys, json, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from multiprocessing import Pool
from data import forms, TEST
from metrics import run, score
from evaluate import field_run
from sim import trajectory
from feats import zfeat
from shipped import model, matrix
KINDS = {"calm": ("wander", {}), "jostled": ("jostle", {}), "jostled+smoothing": ("jostle", dict(tau=0.2, head_smooth=True))}
MODS = {n: model(n) for n in ("balanced", "smooth")}
LIN = {n: matrix(n) for n in MODS}
ZMAX = {n: np.array(json.load(open(os.path.join(HERE, f"../field_{n}.json")))["zmax"]) for n in MODS}
def lin_mod(n):
    m2 = dict(MODS[n]); P = dict(m2["P"]); eps = 1e-5
    P["z1"] = np.eye(48) * eps; P["z2"] = LIN[n] / eps; m2["P"] = P; return m2
def job(args):
    name, kname = args
    kind, kw = KINDS[kname]; fm = forms([name])[0]; out = {}
    for s in range(200, 204):
        tr = trajectory(s, kind=kind, **kw); tr["Z"] = zfeat(tr)
        res = {"rigid": score(fm, tr, run("rigid", fm, tr))}
        for n in MODS:
            trc = dict(tr); trc["Z"] = np.clip(tr["Z"], -ZMAX[n], ZMAX[n])
            res[n + "/network"] = score(fm, trc, field_run(MODS[n], fm, trc))
            res[n + "/matrix"] = score(fm, trc, field_run(lin_mod(n), fm, trc))
        for k, r in res.items(): out.setdefault(k, []).append(r)
    return name, kname, {k: {m: float(np.mean([r[m] for r in v])) for m in v[0]} for k, v in out.items()}
if __name__ == "__main__":
    with Pool(4) as p: R = p.map(job, [(n, k) for k in KINDS for n in TEST])
    per = {}
    for name, k, o in R: per.setdefault(k, {})[name] = o
    json.dump(per, open(os.path.join(os.environ.get("TMPDIR", "/tmp"), "eval_ab.json"), "w"), indent=0)
    for k in KINDS:
        for m in ("balanced/network", "balanced/matrix", "smooth/network", "smooth/matrix"):
            sl = np.mean([per[k][n][m]["slip"] / per[k][n]["rigid"]["slip"] for n in TEST])
            g = lambda q: np.mean([per[k][n][m][q] for n in TEST])
            print(f"{k:18s} {m:18s} slip {sl:.3f}x stretch {g('stretch'):.2f}% head {g('head'):.2f}% wobble {g('hf'):.3f}", flush=True)
