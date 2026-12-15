"""breather-swarm species (Cosmic Shore murmuration fauna). Run: python species.py [--search N]"""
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
# ---------------- breather-swarm ----------------
SLUG, NAME = 'breather-swarm', 'Breather Swarm'
PARAMS = dict(N=300, steps=500, k=12, w_align=2.0, w_coh=0.0, w_sep=1.5, sep_r=1.0,
              noise=0.1, v0=2.0, w_roost=0.05, roost_r=30.0, max_acc=6.0, seed=3,
              rs0=2.5, breath_amp=0.5, breath_T=12.0, w_breath=3.0, w_press=0.6)
SPACE = dict(breath_amp=(0.3, 0.6), w_breath=(1.5, 5.0), w_press=(0.3, 1.2), rs0=(1.8, 3.2), w_align=(1.0, 3.0))

def extra_force(s, t, rng):
    """Breathing rule: a shared internal clock sets each bird's personal-space radius
    rs(t) = rs0 (1 + a sin(2 pi t / T)). Birds repel kNN neighbours inside rs(t) while a constant
    inward pressure toward the centroid holds the cloud together, so the whole flock inflates and
    deflates uniformly (inhale = spacing grows, exhale = tight ball) without splitting."""
    p = s['p']; pos = s['pos']; idx = s['idx']; tt = t * p['dt']
    rs = p['rs0'] * (1 + p['breath_amp'] * np.sin(2 * np.pi * tt / p['breath_T']))
    rel = pos[idx] - pos[:, None, :]; d = np.linalg.norm(rel, axis=-1, keepdims=True) + 1e-9
    rep = -(rel / d * np.clip(rs - d, 0, None)).mean(1)
    c = pos - pos.mean(0); rn = np.linalg.norm(c, axis=1, keepdims=True) + 1e-9
    return p['w_breath'] * rep - p['w_press'] * c / rn * np.minimum(rn / 3.0, 1.0)

def extra_metrics(sim):
    fr = sim['frames']; fr = fr[len(fr) // 5:]
    sp = np.array([np.linalg.norm(f[0] - f[0].mean(0), axis=1).mean() for f in fr])
    x = sp - sp.mean(); x = x * np.hanning(len(x))
    P = np.abs(np.fft.rfft(x)) ** 2; fdt = 2 * sim['params']['dt']
    freqs = np.fft.rfftfreq(len(x), fdt); P[0] = 0
    i = int(np.argmax(P))
    return dict(breath_period_measured=float(1 / freqs[i]) if freqs[i] > 0 else 0.0,
                breath_period_target=float(sim['params']['breath_T']),
                spectral_peak_frac=float(P[max(i - 1, 0):i + 2].sum() / P.sum()),
                spread_amp=float(sp.std() / sp.mean()),
                spread_min=float(sp.min()), spread_max=float(sp.max()))

def score(m):
    return 2 * m['spectral_peak_frac'] + 2 * min(m['spread_amp'], 0.35) + 1.5 * m['polarization']

def render_kwargs(sim):
    pos = sim['frames'][-1][0]; r = np.linalg.norm(pos - pos.mean(0), axis=1); r = r / r.max()
    cols = np.stack([230 - 60 * r, 120 + 40 * r, 90 + 120 * r], 1)  # warm core -> lilac rim
    return dict(colors=cols.astype(np.uint8), bg=(250, 244, 236))

if __name__ == '__main__':
    main()
