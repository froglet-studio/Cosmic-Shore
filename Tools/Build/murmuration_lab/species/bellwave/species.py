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
"""bellwave: agitation waves. Birds the striker gets close to fire a sharp turn; any bird whose
k-neighbours are mostly firing fires too after a short latency (then goes refractory), so the
turn travels through the flock as a band. Birds are coloured by their recent turn rate."""
SLUG = 'bellwave'; OUT = os.path.dirname(os.path.abspath(__file__))
PARAMS = dict(N=300, steps=480, k=10, w_coh=1.0, w_align=1.6, w_sep=1.5, v0=2.0,
              w_roost=0.05, roost_r=22.0, w_pred=0.0, pred_r=3.0, noise=0.2, max_acc=8.0,
              strike_period=120, strike_R=30.0, strike_speed=4.0, strike_start=40,
              startle_r=5.0, thr=0.25, latency=2, fire_len=8, refractory=40, w_turn=7.0, w_strike=0.5, seed=7)

def extra_force(state, t, rng):
    p = state['p']; pos = state['pos']; vel = state['vel']; m = state['mem']; N = len(pos)
    sk = striker_update(state, t, rng)
    if 'fire' not in m:
        m.update(fire=np.full(N, -10**6), primed=np.full(N, -1), fires=[], ev=-1, axis=np.zeros(3))
    fire, primed = m['fire'], m['primed']
    firing = (t - fire) < p['fire_len']
    ready = (t - fire) > p['fire_len'] + p['refractory']
    if sk['active']:
        dpk = np.linalg.norm(pos - sk['pos'], axis=1)
        seed = ready & (dpk < p['startle_r'])
        if seed.any() and not firing.any():
            # new event: turn axis = perpendicular to flock heading, away from the striker
            hd = vel.mean(0); hd /= np.linalg.norm(hd) + 1e-9
            aw = pos.mean(0) - sk['pos']; aw -= aw.dot(hd) * hd
            if np.linalg.norm(aw) < 1e-6: aw = np.cross(hd, [0, 1, 0])
            m['axis'] = aw / np.linalg.norm(aw); m['ev'] += 1
        fire[seed] = t
        for i in np.where(seed)[0]: m['fires'].append((m['ev'], int(i), t))
    # propagation through topological neighbours, with latency
    nb_firing = firing[state['idx']].mean(1)
    newp = ready & (primed < 0) & (nb_firing >= p['thr'])
    primed[newp] = t + p['latency']
    go = (primed >= 0) & (primed <= t)
    fire[go] = t; primed[go] = -1
    for i in np.where(go)[0]: m['fires'].append((m['ev'], int(i), t))
    firing = (t - fire) < p['fire_len']
    h = vel / (np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9)
    ax = m['axis'] - (h @ m['axis'])[:, None] * h
    ax /= np.linalg.norm(ax, axis=1, keepdims=True) + 1e-9
    return p['w_turn'] * firing[:, None] * ax + striker_repulsion(state, sk, p['w_strike'], p['pred_r'])

def turn_rates(sim):
    fr = sim['frames']; out = [np.zeros(len(fr[0][0]))]
    for (p0, v0), (p1, v1) in zip(fr[:-1], fr[1:]):
        a = (v0 * v1).sum(1) / (np.linalg.norm(v0, axis=1) * np.linalg.norm(v1, axis=1) + 1e-9)
        out.append(np.arccos(np.clip(a, -1, 1)))
    return out

def behaviour(sim):
    fires = sim['mem'].get('fires', []); N = sim['params']['N']
    if not fires: return dict(events=0, reach=0.0, onset_dist_corr=0.0, wave_speed=0.0)
    F = np.array(fires); reach, corr, spd = [], [], []
    for ev in np.unique(F[:, 0]):
        e = F[F[:, 0] == ev]
        _, first = np.unique(e[:, 1], return_index=True); e = e[first]
        reach.append(len(e) / N)
        if len(e) > 10:
            t0 = e[:, 2].min(); seeds = e[e[:, 2] == t0][:, 1]
            # need positions at fire time: use recorded frame nearest t (record_every=2)
            fr = sim['frames']; pos = fr[min(len(fr) - 1, int(t0) // 2)][0]
            dist = np.linalg.norm(pos[e[:, 1]] - pos[seeds].mean(0), axis=1)
            corr.append(np.corrcoef(dist, e[:, 2])[0, 1])
            dt = e[:, 2] - t0; ok = dt > 0
            if ok.any(): spd.append(np.polyfit(dt[ok], dist[ok], 1)[0] / sim['params']['dt'])
    return dict(events=int(len(reach)), reach=float(np.mean(reach)), onset_dist_corr=float(np.nanmean(corr) if corr else 0),
                wave_speed=float(np.mean(spd)) if spd else 0.0)

def score(sim):
    b = behaviour(sim); m = metrics(sim)
    return b['reach'] * max(b['onset_dist_corr'], 0) * (0.5 + m['polarization']) * min(b['events'], 3) / 3

SPACE = dict(thr=(0.1, 0.5), latency=(1, 4), fire_len=(4, 12), w_turn=(3.0, 10.0), k=(7, 14), w_align=(1.0, 2.5))
PALETTE = ((235, 210, 150), (40, 20, 60)); BG = (250, 244, 228)

def colors(sim):
    tr = turn_rates(sim); out = []; sm = np.zeros_like(tr[0])
    for r in tr:
        sm = 0.5 * sm + 0.5 * r
        g = np.clip(sm / 0.25, 0, 1)[:, None]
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
