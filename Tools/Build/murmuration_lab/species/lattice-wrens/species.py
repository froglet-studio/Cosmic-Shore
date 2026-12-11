"""lattice-wrens species (Cosmic Shore murmuration fauna). Run: python species.py [--search N]"""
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
# ---------------- lattice-wrens ----------------
SLUG, NAME = 'lattice-wrens', 'Lattice Wrens'
PARAMS = dict(N=300, steps=400, k=12, w_align=1.5, w_coh=0.0, w_sep=0.0, sep_r=1.0,
              noise=0.05, v0=2.0, w_roost=0.05, roost_r=30.0, max_acc=6.0, seed=2,
              w_spring=2.0, d0=2.0, spring_clip=1.5, w_glue=0.3, rep_mult=2.5)
SPACE = dict(w_spring=(1.0, 5.0), d0=(1.5, 2.8), w_align=(0.8, 2.5), noise=(0.02, 0.15), w_glue=(0.0, 0.6), rep_mult=(1.0, 6.0))

def extra_force(s, t, rng):
    """Crystal rule: Hookean spring to each of k=12 topological neighbours with rest length d0
    (stiff short-range repulsion + soft attraction, clipped), replacing cohesion/separation.
    A weak global glue toward the centroid stops surface birds peeling off."""
    p = s['p']; pos = s['pos']; idx = s['idx']
    rel = pos[idx] - pos[:, None, :]; d = np.linalg.norm(rel, axis=-1, keepdims=True) + 1e-9
    stretch = np.clip(d - p['d0'], -p['spring_clip'], p['spring_clip'])
    stretch = np.where(stretch < 0, p['rep_mult'] * stretch, stretch)       # repulsion stiffer than attraction
    f = p['w_spring'] * (stretch * rel / d).mean(1)
    c = pos.mean(0) - pos
    return f + p['w_glue'] * c / (np.linalg.norm(c, axis=1, keepdims=True) + 1e-9)

def extra_metrics(sim):
    fr = sim['frames'][len(sim['frames']) // 2:]
    cvs, q6 = [], []
    for pos, vel in fr:
        d2 = ((pos[:, None] - pos[None]) ** 2).sum(-1); np.fill_diagonal(d2, np.inf)
        nn = np.sqrt(d2.min(1)); cvs.append(nn.std() / nn.mean())
        # spacing regularity of first shell: CV of 6 nearest distances
        s6 = np.sqrt(np.sort(d2, 1)[:, :6]); q6.append((s6.std(1) / s6.mean(1)).mean())
    com = np.array([f[0].mean(0) for f in sim['frames'][len(sim['frames']) // 2:]])
    drift = np.linalg.norm(np.diff(com, axis=0), axis=1).mean() / (2 * sim['params']['dt'])
    return dict(nn_cv=float(np.mean(cvs)), shell6_cv=float(np.mean(q6)), com_speed=float(drift))

def score(m):
    return (1 - 4 * m['nn_cv']) + (0.5 - m['shell6_cv']) + 0.8 * m['polarization'] + 0.2 * min(m['com_speed'], 2)

def render_kwargs(sim):
    rng = np.random.default_rng(3); N = len(sim['frames'][0][0])
    base = np.array([[70, 110, 150], [100, 150, 180], [150, 190, 210]])
    return dict(colors=base[rng.integers(0, 3, N)].astype(np.uint8), bg=(18, 22, 34))

if __name__ == '__main__':
    main()
