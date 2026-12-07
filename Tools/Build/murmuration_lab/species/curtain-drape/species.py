"""curtain-drape species (Cosmic Shore murmuration fauna). Run: python species.py [--search N]"""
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
# ---------------- curtain-drape ----------------
SLUG, NAME = 'curtain-drape', 'Curtain Drape'
PARAMS = dict(N=360, steps=450, k=10, w_align=1.0, w_coh=0.6, w_sep=2.5, sep_r=2.0,
              noise=0.15, v0=2.0, w_roost=0.05, roost_r=40.0, max_acc=6.0, seed=4,
              w_thin=2.5, damp=1.0, rip_A=2.5, rip_k=0.3, rip_w=1.2, H=9.0, w_tall=0.6,
              sweep_S=1.8, sweep_T=16.0, w_sweep=0.8)
SPACE = dict(w_thin=(1.5, 4.0), rip_A=(1.0, 4.0), rip_k=(0.15, 0.45), H=(6.0, 12.0),
             w_tall=(0.3, 1.2), sweep_S=(1.0, 2.5))

def extra_force(s, t, rng):
    """Curtain rule (world frame): birds are pinned near the vertical x-y plane through the
    centroid, displaced by a travelling ripple z = A sin(k x - w t) * (0.5 + y/2H) (bigger at the
    hem like an aurora); each bird owns a fixed height slot in [-H,H] (spring), so the curtain fills evenly top to bottom; a shared slow clock drives
    the whole curtain sideways along +-z (sweep), reversing every T/2."""
    p = s['p']; pos = s['pos']; vel = s['vel']; c = pos - pos.mean(0); tt = t * p['dt']
    acc = np.zeros_like(pos)
    hem = np.clip(0.5 + 0.5 * (p['H'] - c[:, 1]) / p['H'], 0.3, 1.2)
    tz = p['rip_A'] * hem * np.sin(p['rip_k'] * c[:, 0] - p['rip_w'] * tt)
    acc[:, 2] = p['w_thin'] * (tz - c[:, 2]) - p['damp'] * (vel[:, 2] - vel[:, 2].mean())
    N = len(pos); slot = p['H'] * (2 * np.arange(N) / (N - 1) - 1)   # each bird owns a height slot
    acc[:, 1] = p['w_tall'] * np.clip(slot - c[:, 1], -3, 3) - 0.5 * p['damp'] * (vel[:, 1] - vel[:, 1].mean())
    vz = p['sweep_S'] * np.sin(2 * np.pi * tt / p['sweep_T'])
    acc[:, 2] += p['w_sweep'] * (vz - vel[:, 2].mean())
    return acc

def extra_metrics(sim):
    fr = sim['frames'][len(sim['frames']) // 2:]
    thin, vert, hgt, rip = [], [], [], []
    for pos, vel in fr:
        ev, V = pca(pos); thin.append(ev[2]); vert.append(abs(V[1, 2]))  # normal's vertical comp
        c = pos - pos.mean(0); hgt.append(np.ptp(np.percentile(c[:, 1], [5, 95])))
        rip.append(np.abs(c @ V[:, 2]).mean())
    comz = np.array([f[0].mean(0)[2] for f in sim['frames']])
    return dict(pca_ratio3=float(np.mean(thin)), normal_vertical_comp=float(np.mean(vert)),
                height_extent=float(np.mean(hgt)), ripple_depth=float(np.mean(rip)),
                sweep_range_z=float(np.ptp(comz[len(comz) // 4:])))

def score(m):
    return (1 - 5 * m['pca_ratio3']) + (1 - m['normal_vertical_comp']) + 0.05 * min(m['height_extent'], 20) \
        + 0.3 * min(m['ripple_depth'], 2) + 0.03 * min(m['sweep_range_z'], 30)

def render_kwargs(sim):
    ys = np.mean([f[0][:, 1] - f[0][:, 1].mean() for f in sim['frames'][-40:]], 0)
    h = np.clip((ys - np.percentile(ys, 3)) / (np.ptp(np.percentile(ys, [3, 97])) + 1e-9), 0, 1)
    # aurora: green hem -> cyan -> magenta crown
    g = np.array([60, 240, 140]); cy = np.array([60, 200, 230]); mg = np.array([210, 80, 220])
    cols = np.where(h[:, None] < 0.5, g + (cy - g) * (h[:, None] * 2), cy + (mg - cy) * ((h[:, None] - 0.5) * 2))
    return dict(colors=cols.astype(np.uint8), bg=(8, 12, 28))

if __name__ == '__main__':
    main()
