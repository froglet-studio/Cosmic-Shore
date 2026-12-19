# ---- shared snippet (inlined into each species.py) ----
import sys, json, os, time
sys.path.insert(0, '/mnt/project-files/murmuration_fauna')
import numpy as np
from PIL import Image, ImageDraw
from flocklab import simulate, metrics, DEFAULT

def axis_frame(pos, c, a):
    rel = pos - c
    along = rel @ a
    radial = rel - along[:, None] * a
    rho = np.linalg.norm(radial, axis=1) + 1e-9
    rhat = radial / rho[:, None]
    phi = np.cross(a, rhat)
    return rel, along, rho, rhat, phi

def mill_about(pos, vel, c, a):
    """signed mean normalized angular velocity about axis a through c (1 = perfect rotation)."""
    _, _, rho, rhat, phi = axis_frame(pos, c, a)
    v = vel / (np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9)
    return float((v * phi).sum(1).mean())

def render_dyn(sim, path, colfn, size=360, bg=(12, 12, 20), title=None, every=2, fps=20,
               rot_speed=0.004, center_fn=None, center_col=(255, 255, 255), fixed_center=False):
    """render_gif variant with per-frame colours colfn(pos, vel, frame_i) -> (N,3) uint8."""
    fr = sim["frames"][::every]; imgs = []
    allp = np.concatenate([f[0] for f in fr[-20:]])
    ctr = allp.mean(0)
    scale = size * 0.42 / (np.percentile(np.abs(allp - ctr), 98) + 1e-9)
    for i, (pos, vel) in enumerate(fr):
        a = i * rot_speed * every * 2
        R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        cc = ctr if fixed_center else pos.mean(0)
        c = (pos - cc) @ R.T
        z = c[:, 2]; f = 1.0 / (1 + z * scale / size * 0.3)
        x = size / 2 + c[:, 0] * scale * f; y = size / 2 - c[:, 1] * scale * f
        im = Image.new("RGB", (size, size), bg); dr = ImageDraw.Draw(im)
        cols = colfn(pos, vel, i * every)
        if center_fn is not None:
            pc = (center_fn(i * every) - cc) @ R.T
            fz = 1.0 / (1 + pc[2] * scale / size * 0.3)
            px, py = size / 2 + pc[0] * scale * fz, size / 2 - pc[1] * scale * fz
            for rr, al in ((9, 0.25), (6, 0.5), (3.5, 1.0)):
                col = tuple(int(bg[k] * (1 - al) + center_col[k] * al) for k in range(3))
                dr.ellipse([px - rr, py - rr, px + rr, py + rr], fill=col)
        for j in np.argsort(-z):
            r = max(1.0, 1.8 * f[j])
            dr.ellipse([x[j] - r, y[j] - r, x[j] + r, y[j] + r], fill=tuple(int(v) for v in cols[j]))
        if title: dr.text((6, 6), title, fill=(200, 200, 200))
        imgs.append(im.convert("P", palette=Image.ADAPTIVE, colors=48))
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=int(1000 / fps), loop=0, optimize=True)
    return path

def cmap_cols(vals, name):
    import matplotlib
    cm = matplotlib.colormaps[name]
    return (np.array(cm(np.clip(vals, 0, 1)))[:, :3] * 255).astype(np.uint8)

def run_search(PARAMS, SPACE, extra_force_factory, score_fn, n, seed=0):
    """score_fn(sim, mem) -> (score, custom_metrics). Returns best (score, params, m, custom), n."""
    rng = np.random.default_rng(seed); out = []
    for i in range(n):
        prm = dict(PARAMS)
        if i > 0:
            for kk, (lo, hi) in SPACE.items():
                prm[kk] = float(rng.uniform(lo, hi)) if isinstance(lo, float) else int(rng.integers(lo, hi + 1))
        ef, holder = extra_force_factory()
        sim = simulate(prm, ef)
        s, cm = score_fn(sim, holder)
        out.append((s, prm, metrics(sim), cm))
        print(i, round(s, 3), {k: round(v, 3) if isinstance(v, float) else v for k, v in cm.items()}, flush=True)
    out.sort(key=lambda x: -x[0])
    return out

def write_outputs(outdir, slug, sim, m, custom, search_stats, PARAMS):
    os.makedirs(outdir, exist_ok=True)
    json.dump(dict(flocklab=m, custom=custom, search=search_stats, params=PARAMS),
              open(os.path.join(outdir, 'metrics.json'), 'w'), indent=2, default=float)
# ---- end shared snippet ----

SLUG = 'gyre-moths'; OUT = '/mnt/project-files/murmuration_fauna/species/gyre-moths/'
AXIS = np.array([0.35, 1.0, 0.25]); AXIS = AXIS / np.linalg.norm(AXIS)   # hidden, tilted axis
PARAMS = {'N': 300, 'steps': 400, 'k': 6, 'w_align': 0.2, 'w_coh': 0.15, 'w_sep': 1.5, 'sep_r': 1.0, 'v0': 2.0, 'noise': 0.3, 'w_roost': 0.0, 'max_acc': 4.0, 'seed': 1, 'w_tan': 0.883, 'w_rad': 0.5447, 'R0': 11.6043, 'w_tube': 0.4, 'tube_r': 1.9656}

def make_force():
    holder = {}
    def extra_force(state, t, rng):
        p = state['p']; pos, vel = state['pos'], state['vel']
        rel, along, rho, rhat, phi = axis_frame(pos, np.zeros(3), AXIS)
        acc = p['w_tan'] * (p['v0'] * phi - vel)                     # spin up around the hidden axis
        # torus tube: pull toward the core circle (radius R0, height 0), soft inside tube_r
        core = rhat * p['R0']
        d = rel - core; dn = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        acc += -p['w_rad'] * d * np.clip(dn - p['tube_r'], 0, None) / dn * 2 - p['w_tube'] * 0.1 * d
        holder['mem'] = state['mem']
        return acc
    return extra_force, holder

def score(sim, holder):
    fr = sim['frames'][len(sim['frames']) // 2:]
    ma = np.mean([mill_about(p, v, np.zeros(3), AXIS) for p, v in fr])
    # hole fraction: birds within 0.4*R0 of the axis (should be ~0 for a torus)
    hole = np.mean([(axis_frame(p, np.zeros(3), AXIS)[2] < 0.4 * sim['params']['R0']).mean() for p, v in fr])
    m = metrics(sim)
    s = m['milling'] + abs(ma) - m['polarization'] - 2 * hole
    return float(s), dict(axis_mill=float(ma), hole_frac=float(hole))

SPACE = dict(w_tan=(0.3, 1.5), w_rad=(0.1, 0.6), R0=(6.0, 12.0), w_align=(0.2, 1.2), w_coh=(0.1, 0.8), tube_r=(1.0, 4.0))

def colfn(pos, vel, i):
    _, along, rho, rhat, phi = axis_frame(pos, np.zeros(3), AXIS)
    e1 = np.cross(AXIS, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(AXIS, e1)
    ang = (np.arctan2(rhat @ e2, rhat @ e1) / (2 * np.pi)) % 1
    base = cmap_cols(0.15 + 0.7 * np.abs(np.sin(np.pi * ang)), 'magma')
    return base

if __name__ == '__main__':
    t0 = time.time(); stats = dict(n_sims=1, best_score=None)
    if '--search' in sys.argv:
        res = run_search(PARAMS, SPACE, make_force, score, n=12)
        PARAMS = res[0][1]; stats = dict(n_sims=len(res), best_score=res[0][0], best_params=PARAMS)
    ef, h = make_force(); sim = simulate(PARAMS, ef)
    s, cm = score(sim, h); m = metrics(sim); stats['final_score'] = s
    os.makedirs(OUT, exist_ok=True)
    write_outputs(OUT, SLUG, sim, m, cm, stats, PARAMS)
    render_dyn(sim, OUT + SLUG + '.gif', colfn, bg=(18, 14, 26), title='gyre-moths', fixed_center=True)
    print('DONE', m, cm, stats, time.time() - t0)
