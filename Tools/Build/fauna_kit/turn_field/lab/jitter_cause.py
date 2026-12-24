"""What makes the jitter seen equally on both panes? Split the visible wobble of RIBBON vertices (world space, % body
length) into: (1) JUDDER from showing a 30 Hz pose on a 60 Hz display without blending (each held pose sits half a
step off the smooth path), (2) WOBBLE from the path itself (world position minus its own 0.3 s moving average), for
the rigid body and for the matrix field, calm and jostled, with and without the game's 0.2 s steering smoothing."""
import os, sys, json, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from multiprocessing import Pool
from data import forms, TEST
from metrics import run
from evaluate import field_run
from sim import trajectory
from feats import zfeat
from shipped import model, matrix
LIN = matrix("balanced"); MOD = model("balanced")
ZMAX = np.array(json.load(open(os.path.join(HERE, "../field_balanced.json")))["zmax"])
def lin_mod():
    m2 = dict(MOD); P = dict(m2["P"]); eps = 1e-5; P["z1"] = np.eye(48)*eps; P["z2"] = LIN/eps; m2["P"] = P; return m2
LM = lin_mod()
CONDS = {"calm": ("wander", 0.0), "jostled+smooth": ("jostle", 0.2)}
def ema_z(Z, tau=0.1, dt=1/30):          # the game's 0.1 s low-pass of the history
    a = 1-np.exp(-dt/tau); out = Z.copy()
    for i in range(1, len(Z)): out[i] = out[i-1] + (Z[i]-out[i-1])*a
    return out
def wobble(W, nw, L, sel):
    k = 9; cs = np.cumsum(np.pad(W, ((k//2+1, k//2), (0, 0), (0, 0)), mode="edge"), axis=0); sm = (cs[k:]-cs[:-k])/k
    return float(np.linalg.norm(W-sm, axis=2)[nw:-k, sel].mean()/L*100)
def judder(W, nw, L, sel):
    # a held 30 Hz pose on a 60 Hz screen: every other frame sits |dW|/2 off the smooth (blended) path; mean over frames = |dW|/4
    d = np.linalg.norm(W[1:]-W[:-1], axis=2)[nw:, sel]; return float(d.mean()/L*100/4), float(d.mean()/L*100)
def job(args):
    name, cname = args; kind, tau = CONDS[cname]; fm = forms([name])[0]
    sel = fm["feat"][:, 5] > 0.5
    if sel.sum() == 0: return name, cname, None
    out = {}
    for s in range(200, 204):
        tr = trajectory(s, kind=kind, tau=tau, head_smooth=tau > 0); tr["Z"] = np.clip(ema_z(zfeat(tr)), -ZMAX, ZMAX)
        Wr = run("rigid", fm, tr)[0]; Wm = field_run(LM, fm, tr)[0]; nw = tr["nw"]; L = fm["L"]
        jr, stepr = judder(Wr, nw, L, sel); jm, stepm = judder(Wm, nw, L, sel)
        jb, stepb = judder(Wm-Wr, nw, L, sel)      # the bend alone held at 30 Hz while the body moves every frame (the game)
        r = dict(judder_bend=jb, judder_rigid=jr, judder_field=jm, step_field=stepm, wob_rigid=wobble(Wr, nw, L, sel), wob_field=wobble(Wm, nw, L, sel))
        for k, v in r.items(): out.setdefault(k, []).append(v)
    return name, cname, {k: float(np.mean(v)) for k, v in out.items()}
if __name__ == "__main__":
    with Pool(4) as p: R = p.map(job, [(n, c) for c in CONDS for n in TEST])
    res = {}
    for n, c, o in R:
        if o: res.setdefault(c, {})[n] = o
    json.dump(res, open(os.path.join(os.environ.get("TMPDIR", "/tmp"), "jitter_cause.json"), "w"), indent=0)
    for c in CONDS:
        g = lambda k: np.mean([res[c][n][k] for n in res[c]])
        print(f"{c:15s} bodies {len(res[c])}  judder rigid {g('judder_rigid'):.3f}%  judder field {g('judder_field'):.3f}% (step {g('step_field'):.2f}%)  wobble rigid {g('wob_rigid'):.3f}%  wobble field {g('wob_field'):.3f}%  bend-only judder {g('judder_bend'):.3f}%")
