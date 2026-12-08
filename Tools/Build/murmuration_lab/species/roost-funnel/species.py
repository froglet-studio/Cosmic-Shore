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
# ---- roost-funnel ----
# Up axis = y. Phase 1: free murmuration above the roost. Phase 2 (t > t_dusk): a funnel
# attractor - swirl around the vertical axis through the roost, inward pull toward a cone
# whose radius shrinks with height, and a descent drive. Birds touching the roost bed land
# (pinned in place for the rest of the run).
ROOST = np.array([0.0, -22.0, 0.0])
PARAMS = dict(N=300, steps=500, k=10, w_align=1.0, w_coh=0.7, w_sep=1.5, sep_r=1.0,
              v0=2.2, v_relax=0.5, max_acc=5.0, noise=0.25, w_roost=0.08, roost_r=14.0, seed=4,
              t_dusk=90, cone=0.45, w_cone=0.6, w_swirl=1.2, v_desc=1.5, w_desc=1.0, bed_r=6.0, ramp=100)
PARAMS.update({"cone": 0.7983259614735267, "w_cone": 1.182751804898607, "w_swirl": 1.528312976721042, "v_desc": 1.9106429867749428, "w_desc": 1.08844673057094, "t_dusk": 102, "w_coh": 0.39456755351568784})  # best of random search (see metrics.json)
SPACE = dict(cone=(0.2, 0.8), w_cone=(0.3, 1.2), w_swirl=(0.5, 2.0), v_desc=(1.0, 2.4),
             w_desc=(0.4, 1.4), t_dusk=(60, 120), w_coh=(0.3, 1.0))

def extra_force(state, t, rng):
    pos, vel, p, mem = state['pos'], state['vel'], state['p'], state['mem']
    N = len(pos)
    if 'landed' not in mem:
        mem['landed'] = np.zeros(N, bool); mem['perch'] = np.zeros((N, 3)); mem['land_t'] = np.full(N, -1)
    L = mem['landed']
    acc = np.zeros_like(pos)
    if t >= p['t_dusk']:
        a = min(1.0, (t - p['t_dusk']) / p['ramp'])     # dusk intensity ramps up
        # cancel the free-flight spherical roost boundary progressively (it is centred at origin)
        r0 = np.linalg.norm(pos, axis=1, keepdims=True)
        acc += a * p['w_roost'] * pos * np.clip(r0 - p['roost_r'], 0, None) / (r0 + 1e-9)
        rel = pos - ROOST
        h = np.clip(rel[:, 1], 0, None)
        rh = np.linalg.norm(rel[:, [0, 2]], axis=1) + 1e-9
        u = rel[:, [0, 2]] / rh[:, None]
        R = p['cone'] * h + 1.0                         # funnel radius grows with height
        tang = np.stack([-u[:, 1], u[:, 0]], 1)
        vdes_h = p['w_swirl'] * tang * np.clip(rh / (R + 1), 0.3, 1.5)[:, None] * p['v0'] - p['w_cone'] * (rh - R)[:, None] * u
        acc[:, [0, 2]] += a * (vdes_h - vel[:, [0, 2]]) * 0.8
        acc[:, 1] += a * p['w_desc'] * (-p['v_desc'] - vel[:, 1])
        # landing
        land = (~L) & (rel[:, 1] < 0.8) & (rh < p['bed_r'])
        if land.any():
            L[land] = True; mem['land_t'][land] = t
            pp = pos[land].copy(); pp[:, 1] = ROOST[1]; mem['perch'][land] = pp
        # floor for birds that miss the bed: bounce up and back toward the funnel
        low = (~L) & (rel[:, 1] < 0.5)
        acc[low, 1] += 3.0
    if L.any():
        pos[L] = mem['perch'][L]; vel[L] = 0.0          # in-place: pinned on the roost
        acc[L] = 0.0
    return acc

def score_and_metrics(sim):
    fr = sim['frames']; p = sim['params']
    landed = lambda pos: (np.abs(pos[:, 1] - ROOST[1]) < 0.15) & (np.linalg.norm(pos[:, [0, 2]] - ROOST[[0, 2]], axis=1) < p['bed_r'] + 0.5)
    f_end = float(landed(fr[-1][0]).mean())
    # funnel shape during descent: corr(height, horizontal radius) of flying birds, and swirl about vertical axis
    i0 = int(p['t_dusk'] / 2) + 15; cors, swirl = [], []
    for pos, vel in fr[i0:]:
        fl = ~landed(pos)
        if fl.sum() < 20: break
        rel = pos[fl] - ROOST; rh = np.linalg.norm(rel[:, [0, 2]], axis=1)
        cors.append(np.corrcoef(rel[:, 1], rh)[0, 1])
        u = rel[:, [0, 2]] / (rh[:, None] + 1e-9); v = vel[fl][:, [0, 2]]
        swirl.append(np.mean(-u[:, 1] * v[:, 0] + u[:, 0] * v[:, 1]) / (np.linalg.norm(v, axis=1).mean() + 1e-9))
    fc = float(np.nanmean(cors)) if cors else 0.0; sw = float(np.mean(swirl)) if swirl else 0.0
    # landing timeline (frames until 50% landed)
    fl_t = [landed(pos).mean() for pos, _ in fr]
    t50 = next((i * 2 for i, f in enumerate(fl_t) if f >= 0.5), None)
    sc = f_end + 0.5 * max(fc, 0) + 0.3 * abs(sw)
    return float(sc), dict(frac_landed_end=f_end, funnel_corr_height_radius=fc, swirl_index=sw, step_50pct_landed=t50 if t50 is not None else -1)

def colors_fn(N):
    rng = np.random.default_rng(7); t = rng.uniform(0, 1, N)[:, None]
    return (np.array([40, 25, 60]) * (1 - t) + np.array([110, 70, 130]) * t).astype(np.uint8)

if __name__ == '__main__':
    _main('roost-funnel', 'Roost Funnel', PARAMS, SPACE, extra_force, score_and_metrics, colors_fn, bg=(245, 200, 160), n_search=14)
