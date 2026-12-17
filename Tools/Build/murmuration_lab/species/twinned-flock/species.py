"""twinned-flock: two sub-species share one airspace. 'swifts' (fast, slim, agile) and
'barges' (slow, heavy, sluggish). Cohesion is species-specific (kin pull hard, strangers weakly),
alignment is shared across species, and each species prefers a slightly different altitude band
relative to the joint centroid, so they braid and layer instead of fully mixing or splitting.
Run: python species.py [search]"""
import sys, json, os
sys.path.insert(0, '/mnt/project-files/murmuration_fauna')
import numpy as np
from flocklab import simulate, metrics, render_gif

HERE = os.path.dirname(os.path.abspath(__file__))
PARAMS = {'N': 300, 'steps': 500, 'k': 22, 'w_align': 1.0, 'w_coh': 0.0, 'w_sep': 1.5, 'sep_r': 1.0, 'v0': 2.0, 'v_relax': 0.0, 'noise': 0.3, 'w_roost': 0.3, 'roost_r': 6.0, 'seed': 6, 'v_fast': 2.4, 'v_slow': 1.6, 'w_kin': 1.492, 'w_stranger': 1.308, 'layer_dy': 1.952, 'w_layer': 0.187, 'heavy_damp': 0.5, 'w_vrel': 0.6}
LAST = {}

def extra_force(state, t, rng):
    p, pos, vel, mem, idx = state["p"], state["pos"], state["vel"], state["mem"], state["idx"]
    N = len(pos)
    if t == 0:
        mem["sp"] = (np.arange(N) % 2).astype(int)   # 0 = swift, 1 = barge
        LAST["mem"] = mem
    sp = mem["sp"]
    same = (sp[idx] == sp[:, None]).astype(float)[..., None]
    rel = pos[idx] - pos[:, None, :]
    kin = (rel * same).sum(1) / (same.sum(1) + 1e-9)
    strg = (rel * (1 - same)).sum(1) / ((1 - same).sum(1) + 1e-9)
    acc = p["w_kin"] * kin + p["w_stranger"] * strg
    # altitude layering relative to joint centroid
    cy = pos[:, 1].mean(); want = np.where(sp == 0, p["layer_dy"], -p["layer_dy"])
    acc[:, 1] += p["w_layer"] * (cy + want - pos[:, 1])
    # species cruise speeds
    vi = np.where(sp == 0, p["v_fast"], p["v_slow"])
    s = np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9
    acc += p["w_vrel"] * (vi[:, None] - s) * vel / s
    return acc

def _heavy(prm):
    """Heavy birds respond sluggishly: scale their total steering by heavy_damp via a wrapper."""
    def f(state, t, rng):
        a = extra_force(state, t, rng)
        # approximate inertia: cancel part of the *social* acceleration the shared sim applies
        sp = state["mem"]["sp"]; h = sp == 1
        idx = state["idx"]; vel = state["vel"]
        al = vel[idx].mean(1) - vel
        a[h] -= (1 - prm["heavy_damp"]) * prm["w_align"] * al[h]
        return a
    return f

def twin_metrics(sim, mem, tail=0.5):
    fr = sim["frames"]; fr = fr[int(len(fr) * (1 - tail)):]; sp = mem["sp"]
    seg, csep, dy, pa, pb = [], [], [], [], []
    for pos, vel in fr:
        d2 = ((pos[:, None] - pos[None]) ** 2).sum(-1); np.fill_diagonal(d2, np.inf)
        nn = np.argpartition(d2, 6, axis=1)[:, :6]
        seg.append((sp[nn] == sp[:, None]).mean())
        a, b = pos[sp == 0], pos[sp == 1]
        spread = np.linalg.norm(pos - pos.mean(0), axis=1).mean()
        csep.append(np.linalg.norm(a.mean(0) - b.mean(0)) / (spread + 1e-9))
        dy.append(a[:, 1].mean() - b[:, 1].mean())
        sa = np.linalg.norm(vel[sp == 0], axis=1).mean(); sb = np.linalg.norm(vel[sp == 1], axis=1).mean(); pa.append(sa / sb)
    return dict(kin_fraction_6nn=float(np.mean(seg)), centroid_sep_over_spread=float(np.mean(csep)),
                layer_dy=float(np.mean(dy)), speed_ratio_fast_slow=float(np.mean(pa)))

def score(m, g):
    # want braided: kin fraction ~0.75 (0.5 = mixed, 1 = split), still one cloud (csep < 1), polarized
    return -abs(g["kin_fraction_6nn"] - 0.75) * 4 - max(0, g["centroid_sep_over_spread"] - 0.8) * 2 + m["polarization"] - 0.03 * max(0, m["spread"] - 15)

def run(prm):
    sim = simulate(prm, _heavy(prm)); mem = LAST["mem"]
    return sim, mem, metrics(sim), twin_metrics(sim, mem)

if __name__ == "__main__":
    prm = dict(PARAMS); stats = {}
    if len(sys.argv) > 1 and sys.argv[1] == "search":
        space = dict(w_kin=(1.0, 2.0), w_stranger=(0.7, 1.6), layer_dy=(1.0, 3.0), w_layer=(0.1, 0.5), k=(14, 24))
        res = []; rng = np.random.default_rng(4)
        for i in range(10):
            q = dict(PARAMS, steps=350)
            for kk, (lo, hi) in space.items():
                q[kk] = float(rng.uniform(lo, hi)) if isinstance(lo, float) else int(rng.integers(lo, hi + 1))
            _, _, m, g = run(q); res.append((score(m, g), q, g)); print(i, round(res[-1][0], 3), g, flush=True)
        res.sort(key=lambda r: -r[0]); best = res[0]
        prm = dict(best[1], steps=PARAMS["steps"]); stats = dict(n_sims=len(res), best_score=float(best[0]), best_params=prm)
    sim, mem, m, g = run(prm)
    if not stats and os.path.exists(os.path.join(HERE, "metrics_search.json")):
        stats = dict(json.load(open(os.path.join(HERE, "metrics_search.json")))["search"],
                     note="2 searches x10 sims; final = search-best with roost tightened by hand (w_roost 0.1->0.3, roost_r 12->6) to merge into one cloud")
    out = dict(**m, **g, score=float(score(m, g)), params=prm, search=stats)
    json.dump(out, open(os.path.join(HERE, "metrics.json"), "w"), indent=1, default=float)
    cols = np.where(mem["sp"][:, None] == 0, np.array([[230, 60, 110]]), np.array([[30, 110, 120]])).astype(np.uint8)
    render_gif(sim, os.path.join(HERE, "twinned-flock.gif"), every=2, size=360, colors=cols,
               bg=(238, 236, 228), title="twinned-flock (pink=swifts, teal=barges)")
    print(json.dumps(out, default=float))
