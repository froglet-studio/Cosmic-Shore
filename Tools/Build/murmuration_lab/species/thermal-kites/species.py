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
# ---- thermal-kites ----
# Up axis = y. Three invisible thermal columns (vertical cylinders, Gaussian lift profile).
THERMALS = np.array([[18.0, 0.0], [-9.0, 15.6], [-9.0, -15.6]])  # (x, z) column centres
PARAMS = dict(N=220, steps=480, k=10, w_align=0.6, w_coh=0.25, w_sep=1.5, sep_r=1.2,
              v0=2.0, v_relax=0.6, max_acc=4.0, noise=0.25, w_roost=0.0, seed=1,
              th_r=6.0, lift=2.2, sink=0.35, det_r=9.0, w_center=0.6, w_circ=1.4,
              ceiling=14.0, w_glide=1.6, bound_r=32.0)
PARAMS.update({"lift": 1.5988532423993023, "sink": 0.4682497658774521, "w_circ": 1.6355032185188003, "w_center": 0.8153851114812538, "w_glide": 1.4138840868190135, "ceiling": 19.96651922947053, "w_align": 0.9846682710209842})  # best of random search (see metrics.json)
SPACE = dict(lift=(1.4, 3.0), sink=(0.2, 0.6), w_circ=(0.6, 2.2), w_center=(0.2, 1.2),
             w_glide=(0.8, 2.4), ceiling=(8.0, 20.0), w_align=(0.2, 1.0))

def _hdist(pos):
    d = pos[:, None, [0, 2]] - THERMALS[None]          # (N,T,2)
    return d, np.linalg.norm(d, axis=-1)

def extra_force(state, t, rng):
    pos, vel, p, mem = state['pos'], state['vel'], state['p'], state['mem']
    N = len(pos)
    d, r = _hdist(pos)
    if 'mode' not in mem:
        mem['mode'] = np.ones(N, int)                   # 1 = glide, 0 = climb
        mem['tgt'] = rng.integers(0, len(THERMALS), N)
        mem['log_in'] = []; mem['log_y'] = []; mem['switches'] = np.zeros(N)
    mode, tgt = mem['mode'], mem['tgt']
    ar = np.arange(N)
    rt = r[ar, tgt]; dt_ = d[ar, tgt]                   # to target thermal
    inside_any = (r < p['th_r']).any(1)
    near = r.argmin(1)
    # arrive -> climb
    arrive = (mode == 1) & (r[ar, near] < p['th_r'])
    mode[arrive] = 0; tgt[arrive] = near[arrive]
    # top out -> glide to a different thermal
    top = (mode == 0) & (pos[:, 1] > p['ceiling'])
    if top.any():
        nt = (tgt[top] + rng.integers(1, len(THERMALS), top.sum())) % len(THERMALS)
        tgt[top] = nt; mode[top] = 1; mem['switches'][top] += 1
    # lost the thermal while climbing (drifted out) -> glide back toward it
    lost = (mode == 0) & (r[ar, tgt] > p['det_r'])
    mode[lost] = 1
    acc = np.zeros_like(pos)
    rt = r[ar, tgt]; dt_ = d[ar, tgt]
    rhat = dt_ / (rt[:, None] + 1e-9)                   # outward (x,z)
    # vertical: lift inside Gaussian column, sink elsewhere
    lift = p['lift'] * np.exp(-(r / p['th_r']) ** 2).sum(1)
    acc[:, 1] += lift - p['sink']
    c = mode == 0
    vh = vel[:, [0, 2]]
    tang = np.stack([-rhat[:, 1], rhat[:, 0]], 1)      # CCW circling
    ring = 0.6 * p['th_r']
    # climb: velocity target = circle on a ring inside the column
    vdes_c = p['v0'] * tang - p['w_center'] * (rt - ring)[:, None] * rhat
    # glide: velocity target = straight dash toward target column
    vdes_g = -p['v0'] * 1.2 * rhat
    vdes = np.where(c[:, None], vdes_c, vdes_g)
    gain = np.where(c, p['w_circ'], p['w_glide'])[:, None]
    acc[:, [0, 2]] += gain * (vdes - vh)
    acc[~c, 1] += -0.3 * vel[~c, 1]                     # flatten glide path
    # soft world bounds: floor / outer ring
    acc[:, 1] += 2.0 * np.clip(-12.0 - pos[:, 1], 0, None)
    rr = np.linalg.norm(pos[:, [0, 2]], axis=1)
    out = np.clip(rr - p['bound_r'], 0, None) / (rr + 1e-9)
    acc[:, 0] -= 0.5 * out * pos[:, 0]; acc[:, 2] -= 0.5 * out * pos[:, 2]
    mem['log_in'].append(inside_any.mean()); mem['log_y'].append(pos[:, 1].mean())
    mem['log_mode'] = mem.get('log_mode', []) + [c.mean()]
    return acc

def score_and_metrics(sim):
    # recompute from frames so the score does not depend on mem plumbing
    fr = sim['frames']; p = sim['params']
    ins, ys = [], []
    for pos, vel in fr:
        _, r = _hdist(pos); ins.append((r < p['th_r']).any(1).mean()); ys.append(pos[:, 1].mean())
    ins = np.array(ins); ys = np.array(ys)
    tail = slice(len(fr) // 4, None)
    frac_in = float(ins[tail].mean())
    gain = float(ys[-1] - ys[0])
    # occupancy of thermals: how many columns hold >=10% of the flock in the tail (spread across thermals = kites hop)
    pos = fr[-1][0]; _, r = _hdist(pos)
    occ = int(((r < p['th_r']).mean(0) > 0.08).sum())
    # climb rate while in thermals
    vy_in = np.mean([vel[(_hdist(pos)[1] < p['th_r']).any(1), 1].mean() if (_hdist(pos)[1] < p['th_r']).any() else 0 for pos, vel in fr[len(fr)//4:]])
    hops = 0.0
    sc = frac_in + 0.15 * min(gain, 15) / 15 + 0.1 * occ + 0.2 * np.tanh(vy_in) - 0.6 * max(0, frac_in - 0.85)
    return float(sc), dict(frac_in_thermal=frac_in, altitude_gain=gain, thermals_occupied=occ, climb_rate_in_thermal=float(vy_in))

def colors_fn(N):
    rng = np.random.default_rng(3); t = rng.uniform(0, 1, N)[:, None]
    return (np.array([120, 60, 20]) * (1 - t) + np.array([230, 150, 50]) * t).astype(np.uint8)

if __name__ == '__main__':
    _main('thermal-kites', 'Thermal Kites', PARAMS, SPACE, extra_force, score_and_metrics, colors_fn, bg=(205, 225, 245), n_search=16)
