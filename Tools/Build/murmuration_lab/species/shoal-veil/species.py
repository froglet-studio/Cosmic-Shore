import sys, json, os
sys.path.insert(0, '/mnt/project-files/murmuration_fauna')
import numpy as np
from PIL import Image, ImageDraw
from flocklab import simulate, metrics, render_gif, random_search

# ---- striker predator (hook-level) ------------------------------------------
# flocklab's built-in predator (w_pred) homes on the flock centre and parks there,
# so it never "passes". Species that need passes use this striker: it dives through
# the flock along a random line every `strike_period` steps, then leaves.
def striker_update(state, t, rng):
    p = state['p']; m = state['mem']; com = state['pos'].mean(0)
    if 'sk' not in m:
        m['sk'] = dict(pos=com + np.array([1e3, 0, 0]), vel=np.zeros(3), active=False, t0=-10**9)
        m['track'] = []
    sk = m['sk']
    if (t - sk['t0']) >= p['strike_period'] and t >= p.get('strike_start', 40):
        d = rng.normal(size=3); d /= np.linalg.norm(d)
        R = p['strike_R']
        sk.update(pos=com + d * R, vel=-d * p['strike_speed'], active=True, t0=t)
    if sk['active']:
        # mild homing so it actually goes through the centre of a moving flock
        to = com - sk['pos']; dist = np.linalg.norm(to)
        if np.dot(to, sk['vel']) > 0:
            v = 0.95 * sk['vel'] + 0.05 * to / (dist + 1e-9) * p['strike_speed']
            sk['vel'] = v / np.linalg.norm(v) * p['strike_speed']
        sk['pos'] = sk['pos'] + sk['vel'] * p['dt']
        if dist > p['strike_R'] * 1.05 and np.dot(to, sk['vel']) < 0:
            sk['active'] = False
    m['track'].append((sk['pos'].copy(), sk['active']))
    return sk

def striker_repulsion(state, sk, w, r):
    if not sk['active']:
        return np.zeros_like(state['pos'])
    away = state['pos'] - sk['pos']; da = np.linalg.norm(away, axis=1, keepdims=True) + 1e-9
    return w * away / da * np.exp(-da / r) * 4

def run_sim(prm, extra_force):
    """simulate and attach the hook memory (striker track etc.) to the result."""
    holder = {}
    def ef(state, t, rng):
        holder['mem'] = state['mem']
        return extra_force(state, t, rng)
    sim = simulate(prm, ef)
    sim['mem'] = holder.get('mem', {})
    return sim

def pred_series(sim):
    """per recorded frame: (pred_pos, active) for striker species, else built-in predator."""
    tr = sim['mem'].get('track')
    if tr:
        tr = tr[::2][:len(sim['frames'])]
        return np.array([a for a, _ in tr]), np.array([b for _, b in tr])
    return np.array(sim['preds']), np.ones(len(sim['preds']), bool)

def render_dyn(sim, path, colors, size=360, bg=(235, 228, 215), title=None, every=2, fps=20, rot_speed=0.004,
               pred_col=(230, 50, 40)):
    """render_gif variant: colors may be (N,3) or a per-recorded-frame list of (N,3); draws striker."""
    fr = sim['frames'][::every]; imgs = []
    pp, act = pred_series(sim); pp = pp[::every]; act = act[::every]
    allp = np.concatenate([f[0] for f in fr[-20:]])
    scale = size * 0.42 / (np.percentile(np.abs(allp - allp.mean(0)), 98) + 1e-9)
    for i, (pos, vel) in enumerate(fr):
        a = i * rot_speed * every * 2
        R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        c = (pos - pos.mean(0)) @ R.T
        z = c[:, 2]; f = 1.0 / (1 + z * scale / size * 0.3)
        x = size / 2 + c[:, 0] * scale * f; y = size / 2 - c[:, 1] * scale * f
        im = Image.new('RGB', (size, size), bg); dr = ImageDraw.Draw(im)
        cols = colors[i * every] if isinstance(colors, list) else colors
        for j in np.argsort(-z):
            r = max(1.0, 1.8 * f[j])
            dr.ellipse([x[j] - r, y[j] - r, x[j] + r, y[j] + r], fill=tuple(int(v) for v in cols[j]))
        if i < len(act) and act[i]:
            pc = (pp[i] - pos.mean(0)) @ R.T
            px, py = size / 2 + pc[0] * scale, size / 2 - pc[1] * scale
            dr.ellipse([px - 4, py - 4, px + 4, py + 4], fill=pred_col)
        if title: dr.text((6, 6), title, fill=(200, 200, 200) if sum(bg) < 300 else (60, 60, 60))
        imgs.append(im.convert('P', palette=Image.ADAPTIVE, colors=48))
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=int(1000 / fps), loop=0, optimize=True)
    return path
# ---- end kit ------------------------------------------------------------------
"""shoal-veil: flash expansion. A striker diving at the flock triggers a radial burst from the
flock centre (every bird flees straight out), then the cloud re-condenses once it leaves."""
SLUG = 'shoal-veil'; OUT = os.path.dirname(os.path.abspath(__file__))
PARAMS = dict(N=260, steps=480, k=12, w_coh=1.2, w_align=1.0, w_sep=1.5, v0=2.0,
              w_roost=0.08, roost_r=18.0, w_pred=0.0, pred_r=4.0, noise=0.3, max_acc=6.0,
              strike_period=110, strike_R=30.0, strike_speed=5.0, strike_start=40,
              burst=6.0, alarm_r=8.0, recondense=1.0, w_strike=1.0, seed=3)

def extra_force(state, t, rng):
    p = state['p']; pos = state['pos']; m = state['mem']
    sk = striker_update(state, t, rng)
    com = pos.mean(0); c = pos - com
    rn = np.linalg.norm(c, axis=1, keepdims=True) + 1e-9
    dp = np.linalg.norm(sk['pos'] - com)
    alarm = np.exp(-dp / p['alarm_r']) if sk['active'] else 0.0
    a = m.get('a', 0.0); a = max(alarm, 0.9 * a)            # fast attack, slow release
    m['a'] = a
    calm = 1 - min(1, a * 3)
    return (p['burst'] * a * c / rn - p['recondense'] * calm * c / (rn.mean())
            + striker_repulsion(state, sk, p['w_strike'], p['pred_r']))

def spread_series(sim):
    return np.array([np.linalg.norm(f[0] - f[0].mean(0), axis=1).mean() for f in sim['frames']])

def behaviour(sim):
    pp, act = pred_series(sim)
    com = np.array([f[0].mean(0) for f in sim['frames']])
    d = np.where(act, np.linalg.norm(pp - com, axis=1), 60.0)
    s = spread_series(sim); h = len(s) // 5; d, s = d[h:], s[h:]
    # spread lags the predator: compare against predator closeness 6 frames earlier
    lag = 6; close = np.exp(-d / 10.0)
    corr = float(np.corrcoef(close[:-lag], s[lag:])[0, 1])
    return dict(spread_vs_predclose_corr_lag6=corr, spread_min=float(s.min()), spread_max=float(s.max()),
                burst_ratio=float(s.max() / (s.min() + 1e-9)))

def score(sim):
    b = behaviour(sim)
    return b['spread_vs_predclose_corr_lag6'] + 0.4 * min(b['burst_ratio'] - 1, 2.5) - 0.05 * max(b['spread_min'] - 8, 0)

SPACE = dict(burst=(2.0, 9.0), alarm_r=(4.0, 14.0), recondense=(0.3, 2.0), w_coh=(0.6, 1.8), k=(8, 16))
PALETTE = ((40, 110, 130), (170, 220, 225)); BG = (14, 30, 44)

def colors(sim):
    g = np.linspace(0, 1, sim['params']['N'])[:, None]
    return (np.array(PALETTE[0]) * (1 - g) + np.array(PALETTE[1]) * g).astype(np.uint8)

# ---- search / render driver ----------------------------------------------------
def run(prm): return run_sim(prm, extra_force)

def search(n=20, seed=1):
    out = []
    r = np.random.default_rng(seed)
    cands = [dict(PARAMS, _default=True)]
    for i in range(n - 1):
        q = dict(PARAMS)
        for kk, (lo, hi) in SPACE.items():
            q[kk] = float(r.uniform(lo, hi)) if isinstance(lo, float) else int(r.integers(lo, hi + 1))
        cands.append(q)
    for q in cands:
        try:
            sim = run(q); out.append((float(score(sim)), q))
        except Exception as e:
            out.append((-9.0, q))
    out.sort(key=lambda x: -x[0]); return out

if __name__ == '__main__':
    do_search = '--search' in sys.argv
    stats = dict(n_sims=1, best_score=None, searched=False)
    prm = PARAMS
    mj = os.path.join(OUT, 'metrics.json')
    if not do_search and os.path.exists(mj):   # replay the searched best params
        prm = {k: v for k, v in json.load(open(mj))['params'].items() if k != '_default'}
        stats = json.load(open(mj)).get('search', stats)
    if do_search:
        res = search(int(os.environ.get('NSIM', 20)))
        prm = res[0][1]; stats = dict(n_sims=len(res), best_score=res[0][0], searched=True,
                                       default_score=[s for s, q in res if q.get('_default')][0],
                                       best_params={k: prm[k] for k in SPACE})
        print('BEST', res[0][0], stats['best_params'])
    sim = run(prm); m = metrics(sim); b = behaviour(sim)
    stats['score'] = float(score(sim))
    if stats['best_score'] is None: stats['best_score'] = stats['score']
    render_dyn(sim, os.path.join(OUT, SLUG + '.gif'), colors(sim), bg=BG, title=SLUG, every=2)
    json.dump(dict(flocklab_metrics=m, behaviour=b, search=stats, params={k: v for k, v in prm.items()}),
              open(os.path.join(OUT, 'metrics.json'), 'w'), indent=1, default=float)
    print(json.dumps(dict(m=m, b=b, s=stats['score']), default=float))
