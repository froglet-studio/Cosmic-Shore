"""ribbon-starlings species (Cosmic Shore murmuration fauna). Run: python species.py [--search N]"""
import sys, os, json, numpy as np
sys.path.insert(0, '/mnt/project-files/murmuration_fauna')
from flocklab import simulate, metrics, render_gif
HERE = os.path.dirname(os.path.abspath(__file__))

def pca(pos):
    c = pos - pos.mean(0)
    ev, evec = np.linalg.eigh(np.cov(c.T))
    o = np.argsort(ev)[::-1]
    return ev[o] / ev.sum(), evec[:, o]

def run_search(n, seed=0):
    rng = np.random.default_rng(seed); res = []
    for i in range(n):
        prm = dict(PARAMS)
        if i > 0:
            for k, (lo, hi) in SPACE.items():
                prm[k] = float(rng.uniform(lo, hi))
        sim = simulate(prm, extra_force); m = metrics(sim); m.update(extra_metrics(sim))
        s = float(score(m)); res.append((s, prm, m))
        print(i, round(s, 3), {k: round(prm[k], 2) for k in SPACE}, flush=True)
    res.sort(key=lambda x: -x[0]); return res

def main():
    global PARAMS
    stats = dict(n_sims=1, best_score=None)
    bp = os.path.join(HERE, 'best_params.json')
    if '--search' in sys.argv:
        n = int(sys.argv[sys.argv.index('--search') + 1])
        res = run_search(n)
        s, PARAMS, _ = res[0]
        stats = dict(n_sims=n, best_score=s, scores=[r[0] for r in res])
        json.dump(dict(params=PARAMS, stats=stats), open(bp, 'w'), indent=1)
    elif os.path.exists(bp):
        d = json.load(open(bp)); PARAMS = d['params']; stats = d['stats']
    sim = simulate(PARAMS, extra_force)
    m = metrics(sim); m.update(extra_metrics(sim)); m['score'] = float(score(m))
    m['search'] = stats
    json.dump(m, open(os.path.join(HERE, 'metrics.json'), 'w'), indent=1)
    render_gif(sim, os.path.join(HERE, SLUG + '.gif'), every=2, size=360, title=NAME, **render_kwargs(sim))
    print(json.dumps({k: v for k, v in m.items() if k != 'search'}, indent=0))
# ---------------- ribbon-starlings ----------------
SLUG, NAME = 'ribbon-starlings', 'Ribbon Starlings'
PARAMS = dict(N=300, steps=400, k=12, w_align=1.2, w_coh=0.8, w_sep=3.0, sep_r=2.2,
              noise=0.15, v0=2.0, w_roost=0.05, roost_r=30.0, max_acc=6.0, seed=1,
              w_flat=2.0, damp=1.0, fold_A=3.0, fold_k=0.25, fold_k2=0.15, fold_w=0.8)
SPACE = dict(w_flat=(1.0, 4.0), fold_A=(1.5, 5.0), fold_k=(0.12, 0.4), fold_w=(0.4, 1.5),
             sep_r=(1.6, 3.0), w_coh=(0.4, 1.2))

def extra_force(s, t, rng):
    """Sheet rule: each bird is pulled (spring + damping) toward a travelling folded surface
    y = A sin(kx - wt) cos(k2 z + w t/2) in the flock-centred world frame. In-plane spreading
    comes from a wide separation radius; the fold wave makes the sheet roll/undulate."""
    p = s['p']; pos = s['pos']; vel = s['vel']; c = pos - pos.mean(0); tt = t * p['dt']
    ty = p['fold_A'] * np.sin(p['fold_k'] * c[:, 0] - p['fold_w'] * tt) * np.cos(p['fold_k2'] * c[:, 2] + 0.5 * p['fold_w'] * tt)
    acc = np.zeros_like(pos)
    acc[:, 1] = p['w_flat'] * (ty - c[:, 1]) - p['damp'] * (vel[:, 1] - vel[:, 1].mean())
    return acc

def extra_metrics(sim):
    fr = sim['frames'][len(sim['frames']) // 2:]
    r3, nrm, curv = [], [], []
    for pos, vel in fr:
        ev, V = pca(pos); r3.append(ev[2]); n = V[:, 2]; nrm.append(n * np.sign(n[1] + 1e-9))
        c = pos - pos.mean(0)
        # thickness relative to an unfolded plane vs folded surface: residual off best plane
        curv.append(np.abs(c @ n).mean())
    nrm = np.array(nrm)
    ang = np.degrees(np.arccos(np.clip((nrm[1:] * nrm[:-1]).sum(1), -1, 1)))
    fold = np.array(curv)
    return dict(pca_ratio3=float(np.mean(r3)), pca_ratio2=float(np.mean([pca(f[0])[0][1] for f in fr])),
                normal_swing_deg_per_frame=float(ang.mean()),
                normal_swing_range_deg=float(np.degrees(np.arccos(np.clip(nrm @ nrm.mean(0) / np.linalg.norm(nrm.mean(0)), -1, 1))).max()),
                fold_depth_mean=float(fold.mean()), fold_depth_cv=float(fold.std() / (fold.mean() + 1e-9)))

def score(m):
    # thin (low r3) but folding & moving (normal swings, fold depth varies), coherent & polarised
    return (1 - 6 * m['pca_ratio3']) + 0.15 * min(m['normal_swing_deg_per_frame'], 4) + 1.0 * min(m['fold_depth_cv'], 0.5) \
        + 0.8 * m['polarization'] - 0.05 * max(m['spread'] - 25, 0)

def render_kwargs(sim):
    pos = np.mean([f[0] for f in sim['frames'][-30:]], 0); c = pos - pos.mean(0)
    x = (c[:, 0] - c[:, 0].min()) / (np.ptp(c[:, 0]) + 1e-9)
    cols = np.stack([40 + 60 * x, 30 + 120 * x, 120 + 120 * (1 - x)], 1)  # indigo -> teal along ribbon
    return dict(colors=cols.astype(np.uint8), bg=(242, 236, 222))

if __name__ == '__main__':
    main()
