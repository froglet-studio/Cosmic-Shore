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

SLUG = 'spindle-swifts'; OUT = '/mnt/project-files/murmuration_fauna/species/spindle-swifts/'
AX = np.array([0, 0, 1.0])  # both vortex axes point along z (side by side in x)
PARAMS = {'N': 300, 'steps': 400, 'k': 8, 'w_align': 0.5, 'w_coh': 0.2, 'w_sep': 1.5, 'sep_r': 1.0, 'v0': 2.0, 'noise': 0.3, 'w_roost': 0.0, 'max_acc': 4.0, 'seed': 2, 'D': 8.0769, 'R0': 5.2265, 'w_tan': 1.3972, 'w_rad': 0.6895, 'w_flat': 0.3, 'p_swap': 0.427, 'gate': 2.231}

def centres(p):
    return np.array([[-p['D'], 0, 0], [p['D'], 0, 0]])

def make_force():
    holder = {}
    def extra_force(state, t, rng):
        p = state['p']; pos, vel = state['pos'], state['vel']; mem = state['mem']
        C = centres(p)
        if 'g' not in mem:
            mem['g'] = (pos[:, 0] > 0).astype(int); mem['g0'] = mem['g'].copy()
            mem['swaps'] = 0; mem['cool'] = np.zeros(len(pos))
        g = mem['g']; mem['cool'] -= 1
        # swap gate: birds passing through the waist (|x| small, moving toward the other vortex)
        waist = (np.abs(pos[:, 0]) < p['gate']) & (mem['cool'] <= 0)
        flip = waist & (rng.random(len(pos)) < p['p_swap'] * p['dt'] * 4)
        g[flip] = 1 - g[flip]; mem['cool'][flip] = 40; mem['swaps'] += int(flip.sum())
        c = C[g]; spin = np.where(g == 0, 1.0, -1.0)[:, None]        # counter-rotating
        rel, along, rho, rhat, phi = axis_frame(pos, c, AX)
        acc = p['w_tan'] * (p['v0'] * spin * phi - vel)
        acc += p['w_rad'] * (p['R0'] - rho)[:, None] * rhat - p['w_flat'] * along[:, None] * AX
        holder['mem'] = mem
        return acc
    return extra_force, holder

def score(sim, holder):
    p = sim['params']; C = centres(p); fr = sim['frames'][len(sim['frames']) // 2:]
    mL, mR, bal = [], [], []
    for pos, vel in fr:
        L = pos[:, 0] < 0
        mL.append(mill_about(pos[L], vel[L], C[0], AX)); mR.append(mill_about(pos[~L], vel[~L], C[1], AX))
        bal.append(min(L.mean(), 1 - L.mean()) * 2)
    mL, mR, bal = np.mean(mL), np.mean(mR), np.mean(bal)
    mem = holder['mem']; swaps_per_bird = mem['swaps'] / p['N']
    mixed = float((mem['g'] != mem['g0']).mean())
    counter = (mL - mR) / 2          # +1 = perfect counter-rotation
    s = counter + 0.5 * bal + 0.5 * min(swaps_per_bird, 1.0) - 0.3 * max(swaps_per_bird - 2, 0)
    return float(s), dict(mill_left=float(mL), mill_right=float(mR), counter_rotation=float(counter),
                          balance=float(bal), swaps_total=int(mem['swaps']), swaps_per_bird=float(swaps_per_bird),
                          frac_in_other_vortex_at_end=mixed)

SPACE = dict(D=(5.0, 10.0), R0=(3.5, 8.0), w_tan=(0.4, 1.4), w_rad=(0.15, 0.7), p_swap=(0.05, 0.6), gate=(0.8, 3.0))

def colfn(pos, vel, i):
    # colour = birth vortex (teal vs amber); swapped birds show up as the "wrong" colour in a vortex
    g0 = HOLD['mem']['g0']
    cols = np.where(g0[:, None] == 0, np.array([[60, 210, 200]]), np.array([[250, 170, 60]]))
    return cols.astype(np.uint8)

HOLD = {}
if __name__ == '__main__':
    t0 = time.time(); stats = dict(n_sims=1, best_score=None)
    if '--search' in sys.argv:
        res = run_search(PARAMS, SPACE, make_force, score, n=12)
        PARAMS = res[0][1]; stats = dict(n_sims=len(res), best_score=res[0][0], best_params=PARAMS)
    ef, h = make_force(); sim = simulate(PARAMS, ef); HOLD.update(h)
    s, cm = score(sim, h); m = metrics(sim); stats['final_score'] = s
    write_outputs(OUT, SLUG, sim, m, cm, stats, PARAMS)
    render_dyn(sim, OUT + SLUG + '.gif', colfn, bg=(16, 22, 34), title='spindle-swifts', fixed_center=True, rot_speed=0.0015)
    print('DONE', m, cm, stats, time.time() - t0)
