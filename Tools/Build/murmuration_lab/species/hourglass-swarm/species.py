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
"""hourglass-swarm: under threat the flock splits along an axis perpendicular to the striker's
path into two lobes pulled apart, leaving a thin neck of birds through which the striker passes;
once the threat fades the lobes re-merge."""
SLUG = 'hourglass-swarm'; OUT = os.path.dirname(os.path.abspath(__file__))
PARAMS = dict(N=300, steps=480, k=12, w_coh=1.0, w_align=1.0, w_sep=1.5, v0=2.0,
              w_roost=0.06, roost_r=20.0, w_pred=0.0, pred_r=4.0, noise=0.25, max_acc=6.0,
              strike_period=150, strike_R=34.0, strike_speed=3.0, strike_start=40,
              alarm_r=12.0, lobe_L=8.0, w_lobe=1.5, w_squeeze=0.6, w_merge=0.6, w_strike=0.8, seed=11)

def extra_force(state, t, rng):
    p = state['p']; pos = state['pos']; m = state['mem']
    sk = striker_update(state, t, rng)
    com = pos.mean(0); c = pos - com
    dp = np.linalg.norm(sk['pos'] - com)
    alarm = np.exp(-dp / p['alarm_r']) if sk['active'] else 0.0
    a = max(alarm, 0.97 * m.get('a', 0.0)); m['a'] = a
    if sk['active'] and m.get('t0') != sk['t0']:
        v = sk['vel'] / (np.linalg.norm(sk['vel']) + 1e-9)
        # split axis: the flock's longest extent perpendicular to striker path
        cp = c - np.outer(c @ v, v); w, U = np.linalg.eigh(cp.T @ cp)
        m['u'] = U[:, -1]; m['t0'] = sk['t0']
    u = m.get('u', np.array([1.0, 0, 0]))
    s = c @ u; side = np.sign(s + 1e-9)[:, None]
    target = side * p['lobe_L'] * u                                # lobe centres at com +- L u
    perp = c - np.outer(s, u)                                      # off-axis offset
    f = a * (p['w_lobe'] * (target - np.outer(s, u)) / p['lobe_L'] * 2
             - p['w_squeeze'] * perp * np.exp(-(s / 3.0) ** 2)[:, None])  # pinch the middle -> neck
    f += (1 - a) * p['w_merge'] * (-c) * 0.05
    return f + striker_repulsion(state, sk, p['w_strike'], p['pred_r'])

def neck_series(sim):
    out = []
    for pos, vel in sim['frames']:
        c = pos - pos.mean(0); w, U = np.linalg.eigh(c.T @ c); s = c @ U[:, -1]
        hst, _ = np.histogram(s, bins=15, range=(s.min(), s.max()))
        mid = hst[6:9].mean(); lobes = (hst[:7].max() + hst[8:].max()) / 2
        out.append(mid / (lobes + 1e-9))
    return np.array(out)

def behaviour(sim):
    pp, act = pred_series(sim)
    com = np.array([f[0].mean(0) for f in sim['frames']])
    d = np.where(act, np.linalg.norm(pp - com, axis=1), 99.0)
    nk = neck_series(sim); thr = d < 12; calm = d > 40
    h = len(nk) // 6; thr[:h] = False; calm[:h] = False
    a = float(nk[thr].mean()) if thr.any() else 1.0
    b = float(nk[calm].mean()) if calm.any() else 1.0
    return dict(neck_ratio_threat=a, neck_ratio_calm=b, neck_min=float(nk[h:].min()))

def score(sim):
    b = behaviour(sim)
    return (b['neck_ratio_calm'] - b['neck_ratio_threat']) + 0.5 * (1 - b['neck_ratio_threat'])

SPACE = dict(lobe_L=(4.0, 14.0), w_lobe=(0.5, 3.0), w_squeeze=(0.0, 1.5), w_merge=(0.2, 1.5), alarm_r=(6.0, 18.0))
PALETTE = ((250, 140, 60), (120, 40, 150)); BG = (18, 12, 24)

def colors(sim):
    # colour by side of the split axis each frame (orange / violet lobes, neck blends)
    out = []
    for pos, vel in sim['frames']:
        c = pos - pos.mean(0); w, U = np.linalg.eigh(c.T @ c); s = c @ U[:, -1]
        g = np.clip(0.5 + s / (np.abs(s).max() + 1e-9), 0, 1)[:, None]
        out.append((np.array(PALETTE[0]) * (1 - g) + np.array(PALETTE[1]) * g).astype(np.uint8))
    return out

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
