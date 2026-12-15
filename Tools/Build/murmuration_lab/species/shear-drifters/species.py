# ---- shared boilerplate (copied into each species.py) ----
import sys, json, os
sys.path.insert(0, '/mnt/project-files/murmuration_fauna')
import numpy as np
from flocklab import simulate, metrics, render_gif

def _search(base, space, score_and_metrics, extra_force, n=16, seed=0):
    rng = np.random.default_rng(seed); out = []
    for i in range(n):
        prm = dict(base)
        if i > 0:
            for kk, (lo, hi) in space.items():
                prm[kk] = float(rng.uniform(lo, hi)) if isinstance(lo, float) else int(rng.integers(lo, hi + 1))
        sim = simulate(prm, extra_force)
        sc, cm = score_and_metrics(sim)
        out.append((sc, prm, cm)); print(i, round(sc, 3), {k: round(v, 3) for k, v in cm.items()}, flush=True)
    out.sort(key=lambda x: -x[0]); return out

def _main(slug, name, PARAMS, SPACE, extra_force, score_and_metrics, colors_fn, bg, n_search=16):
    here = os.path.dirname(os.path.abspath(__file__))
    stats = {}
    params = dict(PARAMS)
    if '--search' in sys.argv:
        res = _search(PARAMS, SPACE, score_and_metrics, extra_force, n=n_search)
        params = res[0][1]
        stats = dict(n_sims=len(res), best_score=res[0][0], base_score=[r[0] for r in res if r[1] == PARAMS][0] if any(r[1] == PARAMS for r in res) else None,
                     best_params={k: params[k] for k in SPACE})
        print('BEST', json.dumps(stats['best_params']))
    elif os.path.exists(os.path.join(here, 'metrics.json')):
        stats = json.load(open(os.path.join(here, 'metrics.json'))).get('search', {})
    sim = simulate(params, extra_force)
    sc, cm = score_and_metrics(sim)
    m = metrics(sim)
    out = dict(flocklab=m, behavior=cm, score=sc, search=stats, params=params)
    json.dump(out, open(os.path.join(here, 'metrics.json'), 'w'), indent=1, default=float)
    render_gif(sim, os.path.join(here, slug + '.gif'), every=2, size=360, colors=colors_fn(params['N']), bg=bg, title=name)
    print('score', sc, cm, m)
    return sim
# ---- shear-drifters ----
# Up axis = y, wind blows along +x. Wind speed grows with height (vertical shear) and
# gust fronts sweep through the flock. Birds hold an upwind heading (-x).
PARAMS = dict(N=260, steps=440, k=20, w_align=1.0, w_coh=1.6, w_sep=1.5, sep_r=1.0,
              v0=2.0, v_relax=0.5, max_acc=5.0, noise=0.25, w_roost=0.0, seed=2,
              wind0=1.0, shear=0.25, gust=1.6, gust_every=70, drag=0.7, w_head=1.0, w_alt=0.3)
SPACE = dict(shear=(0.05, 0.25), w_head=(0.3, 1.2), w_coh=(1.0, 2.5), k=(14, 30),
             w_align=(0.5, 1.5), drag=(0.4, 1.2), w_alt=(0.0, 0.6))

def wind(pos, t, p, mem):
    com = pos.mean(0)
    W = np.zeros_like(pos)
    W[:, 0] = p['wind0'] + p['shear'] * (pos[:, 1] - com[1])
    # gust front: a Gaussian slab travelling downwind through the flock, retriggered periodically
    ph = t % p['gust_every']
    xg = com[0] - 20 + ph * 0.1 * 6.0
    W[:, 0] += p['gust'] * np.exp(-((pos[:, 0] - xg) / 5.0) ** 2) * (ph < 60)
    # light turbulence (curl-free-ish swirl)
    W[:, 1] += 0.3 * np.sin(0.3 * pos[:, 0] + 0.05 * t)
    W[:, 2] += 0.3 * np.cos(0.25 * pos[:, 1] - 0.04 * t)
    return W

def extra_force(state, t, rng):
    pos, vel, p, mem = state['pos'], state['vel'], state['p'], state['mem']
    W = wind(pos, t, p, mem)
    acc = p['drag'] * W
    hdes = np.array([-1.0, 0.0, 0.0])
    acc += p['w_head'] * (hdes * p['v0'] - vel)
    acc[:, 1] += -p['w_alt'] * (pos[:, 1] - pos[:, 1].mean()) * 0.2   # mild altitude-band keeping
    return acc

def score_and_metrics(sim):
    fr = sim['frames']; p = sim['params']; tail = fr[len(fr) // 2:]
    el, ax, lean, coh = [], [], [], []
    for pos, vel in tail:
        c = pos - pos.mean(0)
        w, V = np.linalg.eigh(np.cov(c.T)); e1 = V[:, -1]
        el.append(np.sqrt(w[-1] / max(w[-2], 1e-9)))
        ax.append(abs(e1[0]))
        e1 = e1 * np.sign(e1[0] + 1e-12)
        lean.append(np.degrees(np.arctan2(e1[1], abs(e1[0]))))
        # largest connected cluster fraction (link if within 2.5 x mean nn distance)
        d2 = ((pos[:, None] - pos[None]) ** 2).sum(-1); np.fill_diagonal(d2, np.inf)
        thr = (2.5 * np.sqrt(d2.min(1)).mean()) ** 2; A = d2 < thr
        lab = -np.ones(len(pos), int); best = 0
        for s0 in range(len(pos)):
            if lab[s0] >= 0: continue
            st = [s0]; lab[s0] = s0; cnt = 0
            while st:
                q = st.pop(); cnt += 1
                for nb in np.nonzero(A[q] & (lab < 0))[0]: lab[nb] = s0; st.append(nb)
            best = max(best, cnt)
        coh.append(best / len(pos))
    x0 = fr[len(fr) // 2][0][:, 0].mean(); x1 = fr[-1][0][:, 0].mean()
    T = (len(fr) - len(fr) // 2) * 2 * p['dt']
    upwind = float(-(x1 - x0) / T)
    m = dict(elongation=float(np.mean(el)), axis_along_wind=float(np.mean(ax)),
             lean_deg=float(np.mean(lean)), cohesion=float(np.mean(coh)), upwind_speed=upwind)
    sc = (2 * m['cohesion'] + 0.4 * min(m['elongation'], 4) / 4 + 0.4 * m['axis_along_wind']
          + 0.3 * np.tanh(upwind / 0.3) + 0.2 * min(abs(m['lean_deg']), 30) / 30)
    return float(sc), m

def colors_fn(N):
    rng = np.random.default_rng(5); t = rng.uniform(0, 1, N)[:, None]
    return (np.array([30, 70, 90]) * (1 - t) + np.array([90, 190, 200]) * t).astype(np.uint8)

if __name__ == '__main__':
    _main('shear-drifters', 'Shear Drifters', PARAMS, SPACE, extra_force, score_and_metrics, colors_fn, bg=(232, 238, 240), n_search=8)
