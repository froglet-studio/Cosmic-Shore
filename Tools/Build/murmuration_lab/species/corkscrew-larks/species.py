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

SLUG = 'corkscrew-larks'; OUT = '/mnt/project-files/murmuration_fauna/species/corkscrew-larks/'
UP = np.array([0, 1.0, 0])
PARAMS = {'N': 300, 'steps': 500, 'k': 8, 'w_align': 0.5, 'w_coh': 0.2, 'w_sep': 1.5, 'sep_r': 1.0, 'v0': 2.2, 'noise': 0.3, 'w_roost': 0.0, 'max_acc': 5.0, 'seed': 3, 'R0': 3.0, 'climb': 0.45, 'H': 12.5246, 'w_tan': 1.3903, 'w_rad': 1.0, 'R_out': 11.0, 'sink': 1.1}

def make_force():
    holder = {}
    def extra_force(state, t, rng):
        p = state['p']; pos, vel = state['pos'], state['vel']; mem = state['mem']
        if 'mode' not in mem:
            mem['mode'] = np.zeros(len(pos), int); mem['laps'] = np.zeros(len(pos), int)
        mode = mem['mode']
        rel, along, rho, rhat, phi = axis_frame(pos, np.zeros(3), UP)
        y = along
        # transitions: top of column -> peel off; below base (outside) -> re-enter
        peel = (mode == 0) & (y > p['H']); mode[peel] = 1
        back = (mode == 1) & (y < -2.0); mode[back] = 0; mem['laps'][back] += 1
        c = p['climb']
        # climbing: helical desired velocity, radius R0
        d_in = p['v0'] * (np.sqrt(1 - c * c) * phi + c * UP)
        a_in = p['w_tan'] * (d_in - vel) + p['w_rad'] * (p['R0'] - rho)[:, None] * rhat
        # peeling: swing outward to R_out and glide down, keeping the spin direction
        d_out = p['v0'] * (0.6 * phi - p['sink'] * UP * 0.7)
        a_out = p['w_tan'] * (d_out - vel) + p['w_rad'] * 0.6 * (p['R_out'] - rho)[:, None] * rhat
        # near the floor, the outer ring is funnelled back toward the column
        floor = (mode == 1) & (y < 1.0)
        a_out[floor] += (p['w_rad'] * (p['R0'] - rho[floor]))[:, None] * rhat[floor]
        acc = np.where(mode[:, None] == 0, a_in, a_out)
        holder['mem'] = mem
        return acc
    return extra_force, holder

def score(sim, holder):
    p = sim['params']; fr = sim['frames'][len(sim['frames']) // 2:]
    mills, climbv, frac_climb = [], [], []
    for pos, vel in fr:
        rho = np.linalg.norm(pos[:, [0, 2]], axis=1); inner = rho < (p['R0'] + p['R_out']) / 2
        mills.append(mill_about(pos, vel, np.zeros(3), UP))
        climbv.append(vel[inner, 1].mean() / p['v0'] if inner.any() else 0)
        frac_climb.append(inner.mean())
    laps = holder['mem']['laps']
    lap_rate = laps.mean()
    s = abs(np.mean(mills)) + 2 * np.clip(np.mean(climbv), 0, 0.6) + 0.5 * min(lap_rate, 2) / 2 + 0.5 * (1 - abs(np.mean(frac_climb) - 0.6))
    return float(s), dict(helix_mill=float(np.mean(mills)), inner_climb_speed_frac=float(np.mean(climbv)),
                          frac_in_column=float(np.mean(frac_climb)), mean_recycles_per_bird=float(lap_rate),
                          frac_birds_recycled=float((laps > 0).mean()))

SPACE = dict(R0=(2.5, 6.0), climb=(0.25, 0.65), H=(9.0, 18.0), w_tan=(0.5, 1.5), R_out=(7.0, 14.0), sink=(0.4, 1.2))

def colfn(pos, vel, i):
    # colour by height: deep violet at the base -> gold at the crown
    y = pos[:, 1]; v = (y + 3) / (PARAMS['H'] + 5)
    return cmap_cols(0.1 + 0.85 * v, 'plasma')

if __name__ == '__main__':
    t0 = time.time(); stats = dict(n_sims=1, best_score=None)
    if '--search' in sys.argv:
        res = run_search(PARAMS, SPACE, make_force, score, n=12)
        PARAMS = res[0][1]; stats = dict(n_sims=len(res), best_score=res[0][0], best_params=PARAMS)
    ef, h = make_force(); sim = simulate(PARAMS, ef)
    s, cm = score(sim, h); m = metrics(sim); stats['final_score'] = s
    write_outputs(OUT, SLUG, sim, m, cm, stats, PARAMS)
    render_dyn(sim, OUT + SLUG + '.gif', colfn, bg=(14, 18, 30), title='corkscrew-larks', fixed_center=True)
    print('DONE', m, cm, stats, time.time() - t0)
