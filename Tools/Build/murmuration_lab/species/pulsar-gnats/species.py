"""pulsar-gnats: each gnat carries a Kuramoto phase oscillator coupled to its kNN; flashing
(phase near 0) makes neighbours pull together, so sync -> rhythmic swarm contraction.
Run: python species.py [search]"""
import sys, json, os, colorsys
sys.path.insert(0, '/mnt/project-files/murmuration_fauna')
import numpy as np
from PIL import Image, ImageDraw
from flocklab import simulate, metrics

HERE = os.path.dirname(os.path.abspath(__file__))
PARAMS = {'N': 300, 'steps': 500, 'k': 24, 'w_align': 0.35, 'w_coh': 0.675, 'w_sep': 1.8, 'sep_r': 0.9, 'v0': 1.6, 'v_relax': 0.6, 'noise': 0.917, 'w_roost': 0.5, 'roost_r': 4.0, 'seed': 5, 'max_acc': 6.0, 'omega': 1.2, 'omega_sd': 0.083, 'K': 0.403, 'w_flash': 7.099, 'flash_sharp': 6.0}
LAST = {}

def extra_force(state, t, rng):
    p, pos, mem, idx = state["p"], state["pos"], state["mem"], state["idx"]
    N = len(pos)
    if t == 0:
        g = np.random.default_rng(p["seed"] + 7)
        mem["th"] = g.uniform(0, 2 * np.pi, N)
        mem["om"] = g.normal(p["omega"], p["omega_sd"], N)
        mem["ph_hist"] = []; LAST["mem"] = mem
    th = mem["th"]
    if t % 2 == 0: mem["ph_hist"].append(th.copy())
    coup = np.sin(th[idx] - th[:, None]).mean(1)
    mem["th"] = (th + p["dt"] * (mem["om"] + p["K"] * coup)) % (2 * np.pi)
    b = ((1 + np.cos(th)) / 2) ** p["flash_sharp"]       # flash brightness
    rel = pos[idx] - pos[:, None, :]
    # attracted to flashing neighbours, extra strongly while flashing yourself
    wb = b[idx][..., None]
    pull = (rel * wb).sum(1) / (wb.sum(1) + 0.5)
    return p["w_flash"] * (0.4 + b[:, None]) * pull

def sync_metrics(sim, mem, tail=0.5):
    P = np.array(mem["ph_hist"]); s = int(len(P) * (1 - tail))
    R = np.abs(np.exp(1j * P).mean(1))
    spread = np.array([np.linalg.norm(f[0] - f[0].mean(0), axis=1).mean() for f in sim["frames"]])
    sp = spread[s:]; Rt = R[s:]
    bright = (((1 + np.cos(P)) / 2) ** sim["params"]["flash_sharp"]).mean(1)[s:]
    corr = np.corrcoef(bright, -sp)[0, 1] if sp.std() > 1e-6 else 0.0
    return dict(kuramoto_R=float(Rt.mean()), R_initial=float(R[:5].mean()),
                pulse_amp=float(sp.std() / sp.mean()), flash_contract_corr=float(np.nan_to_num(corr)))

def score(m, g):
    # partial-to-strong sync (R~0.9 keeps visible phase waves), big flash-driven pulsing, one cloud
    return -2 * abs(g["kuramoto_R"] - 0.9) + 4 * g["pulse_amp"] + g["flash_contract_corr"] - 0.1 * max(0, m["spread"] - 6)

def run(prm):
    sim = simulate(prm, extra_force); mem = LAST["mem"]
    return sim, mem, metrics(sim), sync_metrics(sim, mem)

def render(sim, mem, path, size=360, every=2, title="pulsar-gnats"):
    fr = sim["frames"][::every]; P = mem["ph_hist"][::every]; sh = sim["params"]["flash_sharp"]
    allp = np.concatenate([f[0] - f[0].mean(0) for f in fr[-30:]])
    scale = size * 0.40 / (np.percentile(np.abs(allp), 98) + 1e-9)
    ctr0 = None; imgs = []
    for i, (pos, vel) in enumerate(fr):
        a = i * 0.006 * every
        R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        ctr = pos.mean(0) if ctr0 is None else 0.9 * ctr0 + 0.1 * pos.mean(0); ctr0 = ctr
        c = (pos - ctr) @ R.T; z = c[:, 2]; f = 1.0 / (1 + z * scale / size * 0.3)
        x = size / 2 + c[:, 0] * scale * f; y = size / 2 - c[:, 1] * scale * f
        im = Image.new("RGB", (size, size), (12, 14, 26)); dr = ImageDraw.Draw(im)
        th = P[i]; b = ((1 + np.cos(th)) / 2) ** sh
        for j in np.argsort(-z):
            h = 0.12 + 0.35 * (th[j] / (2 * np.pi))     # gold->green->teal by phase
            rr, gg, bb = colorsys.hsv_to_rgb(h % 1, 0.85 - 0.6 * b[j], 0.35 + 0.65 * b[j])
            r = max(1.0, (1.3 + 1.6 * b[j]) * f[j])
            dr.ellipse([x[j] - r, y[j] - r, x[j] + r, y[j] + r], fill=(int(rr * 255), int(gg * 255), int(bb * 255)))
        Rk = abs(np.exp(1j * th).mean())
        dr.text((6, 6), f"{title}   sync R={Rk:.2f}", fill=(200, 200, 160))
        imgs.append(im.convert("P", palette=Image.ADAPTIVE, colors=48))
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=50, loop=0, optimize=True)

if __name__ == "__main__":
    prm = dict(PARAMS); stats = {}
    if len(sys.argv) > 1 and sys.argv[1] == "search":
        space = dict(K=(0.2, 0.7), w_flash=(4.0, 10.0), w_coh=(0.2, 1.0), noise=(0.4, 1.0), omega_sd=(0.03, 0.15))
        res = []; rng = np.random.default_rng(2)
        for i in range(10):
            q = dict(PARAMS, steps=350)
            for kk, (lo, hi) in space.items(): q[kk] = float(rng.uniform(lo, hi))
            _, _, m, g = run(q); res.append((score(m, g), q, g)); print(i, round(res[-1][0], 3), g, flush=True)
        res.sort(key=lambda r: -r[0]); best = res[0]
        prm = dict(best[1], steps=PARAMS["steps"]); stats = dict(n_sims=len(res), best_score=float(best[0]), best_params=prm)
    sim, mem, m, g = run(prm)
    if not stats and os.path.exists(os.path.join(HERE, "metrics_search.json")):
        stats = dict(json.load(open(os.path.join(HERE, "metrics_search.json")))["search"],
                     note="search 1 (14 sims, v1 params, k=10) fragmented into internally-synced clumps; search 2 (10 sims) after k=24 + strong roost")
    out = dict(**m, **g, score=float(score(m, g)), params=prm, search=stats)
    json.dump(out, open(os.path.join(HERE, "metrics.json"), "w"), indent=1, default=float)
    render(sim, mem, os.path.join(HERE, "pulsar-gnats.gif"))
    print(json.dumps(out, default=float))
