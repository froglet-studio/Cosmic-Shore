"""kite-tail: comet-shaped flock. Each bird has a rank u in [0,1]: head birds (small u) chase a
wandering Lissajous lure and pack tightly; tail birds follow the head's *past path* with a lag
proportional to u, with alignment and cruise speed falling off along the tail.
Run: python species.py [search]"""
import sys, json, os, colorsys
sys.path.insert(0, '/mnt/project-files/murmuration_fauna')
import numpy as np
from flocklab import simulate, metrics, render_gif

HERE = os.path.dirname(os.path.abspath(__file__))
PARAMS = dict(N=300, steps=500, k=8, w_align=0.3, w_coh=0.4, w_sep=1.5, sep_r=0.8,
              v0=2.4, v_relax=0.0, noise=0.2, w_roost=0.0, roost_r=60.0, seed=4, max_acc=6.0,
              head_frac=0.15, w_lure=3.0, lure_r=14.0, w_path=1.5, max_lag=140,
              w_align_head=1.2, speed_drop=0.1, w_vrel=0.5, head_coh=1.5, w_chain=0.8, chain_w=8)
LAST = {}

def extra_force(state, t, rng):
    p, pos, vel, mem, idx = state["p"], state["pos"], state["vel"], state["mem"], state["idx"]
    N = len(pos)
    if t == 0:
        mem["u"] = np.linspace(0, 1, N); mem["hist"] = []; LAST["mem"] = mem
    u = mem["u"]; head = u < p["head_frac"]
    hc = pos[head].mean(0); mem["hist"].append(hc.copy())
    s = t * p["dt"]; R = p["lure_r"]
    lure = np.array([R * np.sin(0.21 * s), 0.6 * R * np.sin(0.37 * s + 1), R * np.cos(0.13 * s)])
    acc = np.zeros_like(pos)
    dl = lure - pos[head]; acc[head] += p["w_lure"] * dl / (np.linalg.norm(dl, axis=1, keepdims=True) + 1e-9)
    acc[head] += p["head_coh"] * (hc - pos[head])
    tail = ~head
    lag = np.minimum(t, (((u[tail] - p["head_frac"]) / (1 - p["head_frac"])) * p["max_lag"]).astype(int))
    H = np.array(mem["hist"]); target = H[t - lag]
    dt_ = target - pos[tail]
    acc[tail] += p["w_path"] * dt_
    # chain cohesion: each bird is pulled toward the few birds just ahead of it in rank
    cs = np.cumsum(np.vstack([np.zeros((1, 3)), pos]), axis=0); w = int(p["chain_w"])
    i = np.arange(N); lo = np.maximum(0, i - w); hi = np.maximum(i, 1)
    ahead = (cs[hi] - cs[lo]) / (hi - lo)[:, None]
    acc[tail] += p["w_chain"] * (ahead[tail] - pos[tail])
    # alignment gradient (head copies neighbours strongly, tail loosely)
    al = vel[idx].mean(1) - vel
    acc += (p["w_align_head"] * (1 - u))[:, None] * al
    # per-bird cruise speed gradient
    vi = p["v0"] * (1 - p["speed_drop"] * u + p["speed_drop"] * 0.5)
    sp = np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9
    acc += p["w_vrel"] * (vi[:, None] - sp) * vel / sp
    return acc

def comet_metrics(sim, mem, tail=0.5):
    fr = sim["frames"]; fr = fr[int(len(fr) * (1 - tail)):]; u = mem["u"]; hf = sim["params"]["head_frac"]
    el, dens, sc = [], [], []
    for pos, vel in fr:
        c = pos - pos.mean(0); ev = np.sqrt(np.sort(np.linalg.eigvalsh(np.cov(c.T)))[::-1] + 1e-9)
        el.append(ev[0] / ev[1])
        hp = pos[u < hf]; tp = pos[u > 0.7]
        dens.append(np.linalg.norm(tp - tp.mean(0), axis=1).mean() / (np.linalg.norm(hp - hp.mean(0), axis=1).mean() + 1e-9))
        sc.append(np.corrcoef(u, np.linalg.norm(vel, axis=1))[0, 1])
        # path length of the curve vs straight distance head-tail
    pos = fr[-1][0]; order = np.argsort(u); seg = pos[order][::15]
    sinu = np.linalg.norm(np.diff(seg, axis=0), axis=1).sum() / (np.linalg.norm(seg[-1] - seg[0]) + 1e-9)
    hp = pos[u < hf]; hr = np.linalg.norm(hp - hp.mean(0), axis=1).mean()
    steps_ = np.linalg.norm(np.diff(seg, axis=0), axis=1)
    return dict(tail_arc_over_head_radius=float(steps_.sum() / (hr + 1e-9)), max_chain_gap=float(steps_.max()),
                elongation=float(np.mean(el)), tail_head_spread_ratio=float(np.mean(dens)),
                speed_rank_corr=float(np.mean(sc)), sinuosity=float(sinu))

def score(m, g):
    return min(g["elongation"], 8) + min(g["tail_head_spread_ratio"], 4) + 2 * min(g["sinuosity"], 1.6) - 0.05 * max(0, m["spread"] - 25)

def run(prm):
    sim = simulate(prm, extra_force); mem = LAST["mem"]
    return sim, mem, metrics(sim), comet_metrics(sim, mem)

def colours(u):
    return np.array([[int(255 * c) for c in colorsys.hsv_to_rgb(0.02 + 0.55 * x, 0.9 - 0.4 * x, 0.95 - 0.45 * x)] for x in u], dtype=np.uint8)

if __name__ == "__main__":
    prm = dict(PARAMS); stats = {}
    if len(sys.argv) > 1 and sys.argv[1] == "search":
        space = dict(w_path=(0.2, 1.5), max_lag=(80, 200), w_chain=(0.3, 2.0), speed_drop=(0.0, 0.3), head_coh=(0.5, 2.5))
        res = []; rng = np.random.default_rng(3)
        for i in range(10):
            q = dict(PARAMS, steps=350)
            for kk, (lo, hi) in space.items():
                q[kk] = float(rng.uniform(lo, hi)) if isinstance(lo, float) else int(rng.integers(lo, hi + 1))
            _, _, m, g = run(q); res.append((score(m, g), q, g)); print(i, round(res[-1][0], 3), g, flush=True)
        res.sort(key=lambda r: -r[0]); best = res[0]
        prm = dict(best[1], steps=PARAMS["steps"]); stats = dict(n_sims=len(res), best_score=float(best[0]), best_params=prm)
    sim, mem, m, g = run(prm)
    out = dict(**m, **g, score=float(score(m, g)), params=prm, search=stats)
    json.dump(out, open(os.path.join(HERE, "metrics.json"), "w"), indent=1, default=float)
    render_gif(sim, os.path.join(HERE, "kite-tail.gif"), every=2, size=360, colors=colours(mem["u"]),
               bg=(250, 240, 225), title="kite-tail")
    print(json.dumps(out, default=float))
