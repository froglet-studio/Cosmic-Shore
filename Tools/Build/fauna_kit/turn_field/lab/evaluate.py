import os
"""Score baselines and learned fields on held-out creatures and held-out turns, with the bench's numpy metrics."""
import sys, json, pickle, time, numpy as np
from data import forms, trajs, TEST, TRAIN
from metrics import run, score, H
from sim import DT

def field_run(model, form, tr):
    P, cfg = model["P"], model["cfg"]; t = np.tanh
    def phi(feat):
        h = t(feat @ P["p1"] + P["b1"]); h = t(h @ P["p2"] + P["b2"]); return h @ P["p3"] + P["b3"]
    A = (t(tr["Z"] @ P["z1"]) @ P["z2"])
    if "g1" in P:
        G = 1/(1+np.exp(-(P["gb"] + t(tr["Z"] @ P["g1"]) @ P["g2"]))); s = A[0].copy(); Af = np.empty_like(A)
        for i in range(len(A)): s = s + G[i]*(A[i]-s); Af[i] = s
        A = Af
    A = A.reshape(len(tr["Z"]), -1, cfg["M"])
    def offs(ph, p):
        if cfg.get("param", "disp") == "disp": return np.einsum("tkm,nm->tnk", A, ph)
        w = np.einsum("tkm,nm->tnk", A[:, :3], ph); d = np.einsum("tkm,nm->tnk", A[:, 3:], ph)
        th = np.sqrt((w**2).sum(-1, keepdims=True)+1e-12); k = w/th; pp = np.broadcast_to(p[None], w.shape)
        rot = pp*np.cos(th) + np.cross(k, pp)*np.sin(th) + k*(k*pp).sum(-1, keepdims=True)*(1-np.cos(th))
        return rot - pp + d
    out = []
    for feat in [form["feat"], form["feat"] + np.array([0, 0, H, 0, 0, 0], np.float32)]:
        o = offs(phi(feat), feat[:, :3])*form["L"]
        body = feat[None, :, :3]*form["L"] + o
        out.append(tr["X"][:, None] + np.einsum("tij,tnj->tni", tr["R"], body))
    return out[0], out[1]

if __name__ == "__main__":
    names = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] != "-" else TEST
    models = sys.argv[2:]
    import os; trs = trajs(range(200, 204), kind=os.environ.get("EVK", "wander")); FS = forms(names)
    methods = ([("rigid", {})] if os.environ.get("RIGID") else [("rigid", {}), ("game_lag", {"sign": -1.0}), ("path", {}), ("ragdoll", {"stiff": 0.5})]) if not models else []
    methods += [("field:"+m, {}) for m in models]
    res = {}
    for fm in FS:
        for meth, kw in methods:
            t0 = time.time(); rs = []
            for tr in trs:
                if meth.startswith("field:"):
                    WW = field_run(pickle.load(open(meth[6:]+"/model.pkl", "rb")), fm, tr)
                else: WW = run("drag" if meth == "ragdoll" else meth, fm, tr, **kw)
                rs.append(score(fm, tr, WW))
            res[(fm["name"], meth)] = {k: float(np.mean([r[k] for r in rs])) for k in rs[0]}
            print(fm["name"], meth, json.dumps({k: round(v, 3) for k, v in res[(fm["name"], meth)].items()}), f"{time.time()-t0:.0f}s", flush=True)
    out = sys.stdout if True else None
    json.dump({f"{a}|{b}": v for (a, b), v in res.items()}, open(f"eval_{os.environ.get('EVK','wander')}_v{os.environ.get('VEL','0')}_{'base' if not models else 'fields'}_{int(time.time())}.json", "w"), indent=0)
