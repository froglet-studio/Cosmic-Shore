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
# ---- omnicrystal-orbiters ----
# Hollow spherical shell around a nucleus at the origin. Radial spring + radial-velocity
# damping keep birds on the shell; alignment is projected onto the local tangent plane so the
# flock keeps streaming over the surface; a weak global spin axis seeds a coherent flow.
# Variant (--gyroid): birds condense onto a gyroid minimal-surface sheet inside a ball.
PARAMS = dict(N=320, steps=420, k=8, w_align=1.0, w_coh=0.15, w_sep=2.5, sep_r=2.2,
              v0=2.2, v_relax=0.8, max_acc=6.0, noise=0.2, w_roost=0.0, seed=5,
              shell_R=12.0, w_rad=1.5, w_rdamp=1.5, w_spin=0.3, w_tanalign=0.8, surface='sphere',
              gyro_scale=0.35, ball_R=14.0)
PARAMS.update({"w_rad": 2.877464819850637, "w_rdamp": 1.65011284827274, "w_spin": 0.6061830762466331, "w_tanalign": 0.7461340432314285, "w_sep": 2.587936480590311, "sep_r": 2.6144142612848533, "k": 6})  # best of random search (see metrics.json)
SPACE = dict(w_rad=(0.6, 3.0), w_rdamp=(0.5, 3.0), w_spin=(0.0, 0.8), w_tanalign=(0.0, 1.5),
             w_sep=(1.0, 4.0), sep_r=(1.2, 3.0), k=(6, 14))

def _gyroid(pos, s):
    x, y, z = (pos * s).T
    f = np.sin(x) * np.cos(y) + np.sin(y) * np.cos(z) + np.sin(z) * np.cos(x)
    g = np.stack([np.cos(x) * np.cos(y) - np.sin(z) * np.sin(x),
                  -np.sin(x) * np.sin(y) + np.cos(y) * np.cos(z),
                  -np.sin(y) * np.sin(z) + np.cos(z) * np.cos(x)], 1) * s
    return f, g

def extra_force(state, t, rng):
    pos, vel, p, idx = state['pos'], state['vel'], state['p'], state['idx']
    acc = np.zeros_like(pos)
    if p['surface'] == 'sphere':
        r = np.linalg.norm(pos, axis=1, keepdims=True) + 1e-9
        n = pos / r
        dist = r - p['shell_R']
    else:
        f, g = _gyroid(pos, p['gyro_scale'])
        gn = np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
        n = g / gn; dist = (f / gn[:, 0])[:, None]       # signed distance approx
        r = np.linalg.norm(pos, axis=1, keepdims=True) + 1e-9
        acc += -1.0 * pos * np.clip(r - p['ball_R'], 0, None) / r   # keep inside the ball
    vr = (vel * n).sum(1, keepdims=True)
    acc += -p['w_rad'] * dist * n - p['w_rdamp'] * vr * n
    # tangent-plane alignment with kNN (removes the normal component of the neighbours' mean)
    nb = vel[idx].mean(1); nb_t = nb - (nb * n).sum(1, keepdims=True) * n
    vt = vel - vr * n
    acc += p['w_tanalign'] * (nb_t - vt)
    # weak global spin about y: seeds a coherent surface current (band flow, with poles as defects)
    if p['w_spin'] > 0:
        spin = np.cross(np.array([0.0, 1.0, 0.0]), pos)
        spin = spin - (spin * n).sum(1, keepdims=True) * n
        sn = np.linalg.norm(spin, axis=1, keepdims=True) + 1e-9
        acc += p['w_spin'] * (spin / sn * p['v0'] - vt) * np.clip(sn / p['shell_R'], 0, 1)
    return acc

def _fib_cells(m=60):
    i = np.arange(m) + 0.5; phi = np.arccos(1 - 2 * i / m); th = np.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)

CELLS = _fib_cells()

def score_and_metrics(sim):
    fr = sim['frames']; p = sim['params']; tail = fr[len(fr) // 2:]
    rs, tf, cov, sp = [], [], [], []
    for pos, vel in tail:
        if p['surface'] == 'sphere':
            c = pos; r = np.linalg.norm(c, axis=1); n = c / (r[:, None] + 1e-9)
            rs.append(r.std() / (r.mean() + 1e-9))
            cov.append(len(np.unique((n @ CELLS.T).argmax(1))) / len(CELLS))
        else:
            f, g = _gyroid(pos, p['gyro_scale']); gn = np.linalg.norm(g, axis=1); n = g / (gn[:, None] + 1e-9)
            rs.append(np.mean(np.abs(f / gn)) / (2 * np.pi / p['gyro_scale']))   # sheet thickness / cell size
            cov.append(len(np.unique(np.floor(pos / 4.0), axis=0)) / max(1, len(pos) / 4))
        s = np.linalg.norm(vel, axis=1); vt = vel - (vel * n).sum(1, keepdims=True) * n
        tf.append((np.linalg.norm(vt, axis=1) / (s + 1e-9)).mean()); sp.append(np.linalg.norm(vt, axis=1).mean())
    m = dict(radial_std_over_mean=float(np.mean(rs)), tangential_fraction=float(np.mean(tf)),
             tangential_speed=float(np.mean(sp)), surface_coverage=float(np.mean(cov)))
    sc = -4 * m['radial_std_over_mean'] + m['tangential_fraction'] + 0.3 * min(m['tangential_speed'] / p['v0'], 1.2) + 0.8 * min(m['surface_coverage'], 1)
    return float(sc), m

def colors_fn(N):
    rng = np.random.default_rng(9); t = rng.uniform(0, 1, N)[:, None]
    return (np.array([60, 30, 140]) * (1 - t) + np.array([60, 220, 230]) * t).astype(np.uint8)

if __name__ == '__main__':
    if '--gyroid' in sys.argv:
        here = os.path.dirname(os.path.abspath(__file__))
        prm = dict(PARAMS, surface='gyroid', N=380, w_spin=0.0, shell_R=0.0, w_rad=2.5, w_coh=0.0, sep_r=1.6)
        sim = simulate(prm, extra_force); sc, cm = score_and_metrics(sim)
        json.dump(dict(flocklab=metrics(sim), behavior=cm, score=sc, params=prm), open(os.path.join(here, 'metrics_gyroid.json'), 'w'), indent=1, default=float)
        render_gif(sim, os.path.join(here, 'omnicrystal-orbiters_gyroid.gif'), every=2, size=360, colors=colors_fn(prm['N']), bg=(12, 10, 28), title='Omnicrystal Orbiters (gyroid)')
        print('gyroid', sc, cm)
    else:
        _main('omnicrystal-orbiters', 'Omnicrystal Orbiters', PARAMS, SPACE, extra_force, score_and_metrics, colors_fn, bg=(12, 10, 28), n_search=16)
