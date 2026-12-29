"""Before/after: low-pass the steering (velocity direction) the jostle comes from, as the game would; score fields."""
import sys, json, pickle, numpy as np
from data import forms, TEST
from sim import trajectory
from feats import zfeat
from metrics import score, run
from evaluate import field_run
FS = forms(TEST); models = {k: pickle.load(open(f"runs/{r}/model.pkl", "rb")) for k, r in [("balanced", "game_balanced"), ("smooth", "game_smooth"), ("calm_middle", "h03")]}
out = {}
for kind in ("jostle", "wander"):
  for tau, hs in [(0, False), (0.1, False), (0.2, False), (0.3, False), (0.2, True)]:
    trs = []
    for s in range(200, 204):
        tr = trajectory(s, kind=kind, tau=tau, head_smooth=hs); tr["Z"] = zfeat(tr); trs.append(tr)
    # steering cost: how far the smoothed path strays from the unsmoothed one (body lengths), and heading lag
    ref = [trajectory(s, kind=kind) for s in range(200, 204)]
    dev = float(np.mean([np.linalg.norm(a["X"]-b["X"], axis=1).mean() for a, b in zip(trs, ref)]))
    for name, m in models.items():
        rs = [score(f, tr, field_run(m, f, tr)) for f in FS for tr in trs]
        rig = [score(f, tr, run("rigid", f, tr)) for f in FS for tr in trs] if name == "balanced" else rig
        r = {k: float(np.mean([x[k] for x in rs])) for k in rs[0]}
        r["slip_rel"] = float(np.mean([a["slip"]/b["slip"] for a, b in zip(rs, rig)])); r["path_shift"] = dev
        out[f"{kind}|tau{tau}{'+head' if hs else ''}|{name}"] = r
        print(kind, tau, hs, name, "slip %.3f rel %.3f jitter %.3f stretch %.2f shift %.3f" % (r["slip"], r["slip_rel"], r["hf"], r["stretch"], dev), flush=True)
json.dump(out, open("steer_ab.json", "w"), indent=1)
