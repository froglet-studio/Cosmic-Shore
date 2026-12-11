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

SLUG = 'halo-dancers'; OUT = '/mnt/project-files/murmuration_fauna/species/halo-dancers/'
PARAMS = {'N': 300, 'steps': 500, 'k': 6, 'w_align': 0.422, 'w_coh': 0.2286, 'w_sep': 1.2, 'sep_r': 0.5931, 'v0': 2.2, 'noise': 0.15, 'w_roost': 0.0, 'max_acc': 6.0, 'seed': 4, 'R0': 10.0, 'w_tan': 1.0344, 'w_rad': 1.3674, 'w_plane': 1.7011, 'tilt': 0.6, 'prec': 0.006, 'nucleus_pull': 0.0}

def normal_at(t, p):
    th, om = p['tilt'], p['prec']
    return np.array([np.sin(th) * np.cos(om * t), np.cos(th), np.sin(th) * np.sin(om * t)])

def make_force():
    holder = {}
    def extra_force(state, t, rng):
        p = state['p']; pos, vel = state['pos'], state['vel']
        n = normal_at(t, p)
        rel, along, rho, rhat, phi = axis_frame(pos, np.zeros(3), n)   # nucleus (omnicrystal) at origin
        acc = p['w_tan'] * (p['v0'] * phi - vel)
        acc += p['w_rad'] * (p['R0'] - rho)[:, None] * rhat - p['w_plane'] * along[:, None] * n
        holder['mem'] = state['mem']
        return acc
    return extra_force, holder

def score(sim, holder):
    p = sim['params']; fr = sim['frames'][len(sim['frames']) // 2:]
    re = sim.get('record_every', 2); start = (len(sim['frames']) - len(fr)) * 2
    thick, mills, track, gaps = [], [], [], []
    for i, (pos, vel) in enumerate(fr):
        t = start + 2 * i; n = normal_at(t, p)
        rel, along, rho, rhat, phi = axis_frame(pos, np.zeros(3), n)
        thick.append(np.sqrt(((rho - p['R0']) ** 2 + along ** 2).mean()) / p['R0'])
        mills.append(mill_about(pos, vel, np.zeros(3), n))
        # fitted ring normal (smallest PCA axis) vs commanded precessing normal
        c = pos - pos.mean(0); w, V = np.linalg.eigh(c.T @ c); track.append(abs(V[:, 0] @ n))
        # angular coverage: fraction of 36 phase bins occupied
        e1 = np.cross(n, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
        ang = np.arctan2(rhat @ e2, rhat @ e1); gaps.append(len(np.unique(((ang + np.pi) / (2 * np.pi) * 36).astype(int))) / 36)
    th, ml, tr, cov = np.mean(thick), np.mean(mills), np.mean(track), np.mean(gaps)
    s = ml + tr + cov - 4 * th
    return float(s), dict(ring_thickness_rel=float(th), ring_mill=float(ml), normal_tracking=float(tr),
                          phase_coverage=float(cov), precession_period_steps=float(2 * np.pi / p['prec']))

SPACE = dict(w_tan=(0.5, 1.6), w_rad=(0.3, 1.5), w_plane=(0.3, 1.8), w_align=(0.1, 1.0), w_coh=(0.0, 0.4), sep_r=(0.4, 1.0))

def colfn(pos, vel, i):
    n = normal_at(i, PARAMS)
    rel, along, rho, rhat, phi = axis_frame(pos, np.zeros(3), n)
    e1 = np.cross(n, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
    ang = ((np.arctan2(rhat @ e2, rhat @ e1) + np.pi) / (2 * np.pi)) % 1
    return cmap_cols(ang, 'hsv')

if __name__ == '__main__':
    t0 = time.time(); stats = dict(n_sims=1, best_score=None)
    if '--search' in sys.argv:
        res = run_search(PARAMS, SPACE, make_force, score, n=12)
        PARAMS = res[0][1]; stats = dict(n_sims=len(res), best_score=res[0][0], best_params=PARAMS)
    ef, h = make_force(); sim = simulate(PARAMS, ef)
    s, cm = score(sim, h); m = metrics(sim); stats['final_score'] = s
    write_outputs(OUT, SLUG, sim, m, cm, stats, PARAMS)
    render_dyn(sim, OUT + SLUG + '.gif', colfn, bg=(8, 8, 16), title='halo-dancers', fixed_center=True,
               center_fn=lambda t: np.zeros(3), center_col=(220, 240, 255))
    print('DONE', m, cm, stats, time.time() - t0)
