"""herald-finches: ~5% informed leaders chase a hidden, wandering goal; the rest follow socially.
Couzin et al. 2005 'effective leadership' style. Run: python species.py [search]"""
import sys, json, os
sys.path.insert(0, '/mnt/project-files/murmuration_fauna')
import numpy as np
from PIL import Image, ImageDraw
from flocklab import simulate, metrics, random_search

HERE = os.path.dirname(os.path.abspath(__file__))
PARAMS = {'N': 260, 'steps': 500, 'k': 21, 'w_align': 0.915, 'w_coh': 1.89, 'w_sep': 1.5, 'sep_r': 1.0, 'v0': 2.2, 'noise': 0.25, 'w_roost': 0.03, 'roost_r': 30.0, 'seed': 3, 'wait_r': 2.04, 'sig_r': 5.547, 'w_sig': 4.52, 'frac_leaders': 0.05, 'w_goal': 3.249, 'goal_r': 15.0, 'goal_period': 180}
LAST = {}

def extra_force(state, t, rng):
    p, pos, mem = state["p"], state["pos"], state["mem"]
    N = len(pos)
    if t == 0:
        nl = max(1, int(round(p["frac_leaders"] * N)))
        mem["leaders"] = np.arange(nl)
        g = np.random.default_rng(p["seed"] + 99)
        mem["waypoints"] = g.normal(0, 1, (20, 3)); mem["waypoints"] *= p["goal_r"] / np.linalg.norm(mem["waypoints"], axis=1, keepdims=True)
        mem["goal_hist"] = []; mem["cent_hist"] = []
        LAST["mem"] = mem
    goal = mem["waypoints"][(t // int(p["goal_period"])) % 20]
    if t % 2 == 0:
        mem["goal_hist"].append(goal.copy()); mem["cent_hist"].append(pos.mean(0))
    acc = np.zeros_like(pos)
    L = mem["leaders"]
    d = goal - pos[L]
    gdir = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
    vel = state["vel"]; ctr = pos.mean(0)
    spread = np.linalg.norm(pos - ctr, axis=1).mean()
    # heralds steer toward the goal but wait (and drift back) when they outrun the flock
    dc = np.linalg.norm(pos[L] - ctr, axis=1, keepdims=True)
    wait = np.exp(-np.clip(dc - 0.5 * spread, 0, None) / p["wait_r"])
    back = (ctr - pos[L]) / (dc + 1e-9)
    acc[L] = p["w_goal"] * (p["v0"] * (wait * gdir + (1 - wait) * back) - vel[L])
    # signalling: conspicuous heralds are copied by followers within sig_r
    F = np.setdiff1d(np.arange(N), L)
    dl = np.linalg.norm(pos[F][:, None, :] - pos[L][None], axis=-1)
    near = dl.argmin(1); w = (dl.min(1) < p["sig_r"]).astype(float)[:, None]
    acc[F] += p["w_sig"] * w * (vel[L][near] - vel[F])
    return acc

def goal_metrics(sim, mem, tail=0.6):
    """tracking: mean cos between centroid velocity and (goal - centroid);
    reach: mean centroid-goal distance in last 40% of each waypoint leg / goal_r."""
    G = np.array(mem["goal_hist"]); C = np.array(mem["cent_hist"])
    s = int(len(G) * (1 - tail))
    cv = np.diff(C, axis=0); tg = (G - C)[:-1]
    cos = (cv * tg).sum(1) / (np.linalg.norm(cv, axis=1) * np.linalg.norm(tg, axis=1) + 1e-9)
    per = int(sim["params"]["goal_period"]) // 2
    late = np.array([(i % per) > 0.6 * per for i in range(len(G))])
    dist = np.linalg.norm(G - C, axis=1)
    # coherence: fraction of followers within 2*spread of centroid
    pos = sim["frames"][-1][0]; c = pos - pos.mean(0); r = np.linalg.norm(c, axis=1)
    return dict(goal_tracking_cos=float(cos[s:].mean()),
                goal_dist_late_norm=float(dist[s:][late[s:]].mean() / sim["params"]["goal_r"]),
                frac_in_main_cloud=float((r < 3 * np.median(r)).mean()))

def score(m, g):
    return g["goal_tracking_cos"] - 0.5 * g["goal_dist_late_norm"] + 0.5 * m["polarization"] + g["frac_in_main_cloud"] - 0.02 * m["spread"]

def run(prm):
    sim = simulate(prm, extra_force); mem = LAST["mem"]
    return sim, mem, metrics(sim), goal_metrics(sim, mem)

def render(sim, mem, path, size=360, every=2, title="herald-finches"):
    fr = sim["frames"][::every]; G = mem["goal_hist"][::every]
    N = len(fr[0][0]); L = set(mem["leaders"].tolist())
    cols = [(255, 120, 20) if j in L else (40, 70, 110) for j in range(N)]
    W0 = np.array(mem["cent_hist"]).mean(0)   # fixed world camera so the flock visibly travels
    scale = size * 0.40 / (sim["params"]["goal_r"] * 1.3)
    imgs = []
    for i, (pos, vel) in enumerate(fr):
        a = i * 0.008 * every
        R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        ctr = W0
        c = (pos - ctr) @ R.T; z = c[:, 2]; f = 1.0 / (1 + z * scale / size * 0.3)
        x = size / 2 + c[:, 0] * scale * f; y = size / 2 - c[:, 1] * scale * f
        im = Image.new("RGB", (size, size), (232, 236, 240)); dr = ImageDraw.Draw(im)
        gc = (G[i] - ctr) @ R.T; gx, gy = size / 2 + gc[0] * scale, size / 2 - gc[1] * scale
        gx, gy = np.clip(gx, 6, size - 6), np.clip(gy, 6, size - 6)
        dr.line([gx - 5, gy - 5, gx + 5, gy + 5], fill=(200, 30, 60), width=2)
        dr.line([gx - 5, gy + 5, gx + 5, gy - 5], fill=(200, 30, 60), width=2)
        order = np.argsort(-z)
        for j in order:
            r = max(0.8, (2.4 if j in L else 1.1) * f[j])
            dr.ellipse([x[j] - r, y[j] - r, x[j] + r, y[j] + r], fill=cols[j])
        dr.text((6, 6), title + "  (orange=heralds, x=hidden goal)", fill=(60, 60, 60))
        imgs.append(im.convert("P", palette=Image.ADAPTIVE, colors=32))
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=50, loop=0, optimize=True)

if __name__ == "__main__":
    prm = dict(PARAMS); stats = {}
    if len(sys.argv) > 1 and sys.argv[1] == "search":
        space = dict(w_goal=(3.0, 7.0), w_coh=(0.8, 2.5), k=(8, 24), w_align=(0.5, 1.2), wait_r=(1.0, 5.0), w_sig=(2.0, 5.0), sig_r=(3.0, 8.0))
        res = []
        rng = np.random.default_rng(1)
        for i in range(10):
            q = dict(PARAMS, steps=350)
            for kk, (lo, hi) in space.items():
                q[kk] = float(rng.uniform(lo, hi)) if isinstance(lo, float) else int(rng.integers(lo, hi + 1))
            _, _, m, g = run(q); res.append((score(m, g), q, g)); print(i, round(res[-1][0], 3), g, flush=True)
        res.sort(key=lambda r: -r[0]); best = res[0]
        prm = dict(best[1], steps=PARAMS["steps"]); stats = dict(n_sims=len(res), best_score=float(best[0]), best_params=prm)
    sim, mem, m, g = run(prm)
    if not stats and os.path.exists(os.path.join(HERE, "metrics_search.json")):
        stats = json.load(open(os.path.join(HERE, "metrics_search.json")))["search"]
    out = dict(**m, **g, score=float(score(m, g)), params=prm, search=stats)
    json.dump(out, open(os.path.join(HERE, "metrics.json"), "w"), indent=1, default=float)
    render(sim, mem, os.path.join(HERE, "herald-finches.gif"))
    print(json.dumps(out, default=float))
