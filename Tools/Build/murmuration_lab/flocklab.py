"""flocklab: shared 3D murmuration-fauna simulator, metrics, search and GIF renderer.

A species = a dict of params + optional `extra_force(state, t, rng) -> (N,3)` hook.
Vectorized numpy, N up to ~600 birds. Topological neighbours (k-nearest, like real
starlings, Ballerini 2008) plus metric separation.

Usage:
    from flocklab import simulate, metrics, render_gif, random_search
"""
import numpy as np
from PIL import Image, ImageDraw

DEFAULT = dict(
    N=300, steps=400, dt=0.1, k=7,               # topological neighbours
    w_align=1.0, w_coh=0.6, w_sep=1.5, sep_r=1.0,
    v0=2.0, v_relax=0.5, max_acc=4.0, noise=0.3,
    w_roost=0.05, roost_r=25.0,                  # soft spherical boundary
    w_pred=0.0, pred_speed=3.0, pred_r=8.0,      # optional predator
    blind_angle=0.0,                             # rear blind cone (radians, half-angle)
    dims=3, seed=0,
)

def _knn(pos, k):
    d = pos[:, None, :] - pos[None, :, :]
    dist2 = (d ** 2).sum(-1)
    np.fill_diagonal(dist2, np.inf)
    idx = np.argpartition(dist2, k, axis=1)[:, :k]
    return idx, dist2

def simulate(params, extra_force=None, record_every=2):
    p = {**DEFAULT, **params}
    rng = np.random.default_rng(p["seed"])
    N, D = p["N"], 3
    pos = rng.normal(0, 6, (N, D))
    vel = rng.normal(0, 1, (N, D))
    if p["dims"] == 2:
        pos[:, 2] = 0; vel[:, 2] = 0
    vel = vel / np.linalg.norm(vel, axis=1, keepdims=True) * p["v0"]
    pred = np.array([p["roost_r"] * 1.5, 0, 0.0]); pred_v = np.zeros(3)
    state = dict(pos=pos, vel=vel, pred=pred, p=p, rng=rng, mem={})
    frames, preds = [], []
    k = min(p["k"], N - 1)
    for t in range(p["steps"]):
        idx, dist2 = _knn(pos, k)
        nb_pos = pos[idx]; nb_vel = vel[idx]
        rel = nb_pos - pos[:, None, :]
        if p["blind_angle"] > 0:
            h = vel / (np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9)
            cosang = (rel * h[:, None, :]).sum(-1) / (np.linalg.norm(rel, axis=-1) + 1e-9)
            vis = (cosang > -np.cos(p["blind_angle"])).astype(float)[..., None]
        else:
            vis = np.ones(idx.shape + (1,))
        nv = vis.sum(1) + 1e-9
        align = (nb_vel * vis).sum(1) / nv - vel
        coh = (rel * vis).sum(1) / nv
        dn = np.linalg.norm(rel, axis=-1, keepdims=True) + 1e-9
        close = (dn < p["sep_r"]).astype(float)
        sep = -(rel / dn ** 2 * close).sum(1)
        acc = p["w_align"] * align + p["w_coh"] * coh + p["w_sep"] * sep
        sp = np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9
        acc += p["v_relax"] * (p["v0"] - sp) * vel / sp
        r = np.linalg.norm(pos, axis=1, keepdims=True)
        acc += -p["w_roost"] * pos * np.clip(r - p["roost_r"], 0, None) / (r + 1e-9)
        if p["w_pred"] > 0:
            com = pos.mean(0)
            to = com - pred; pred_v = 0.9 * pred_v + 0.1 * to / (np.linalg.norm(to) + 1e-9) * p["pred_speed"]
            pred = pred + pred_v * p["dt"]; state["pred"] = pred
            away = pos - pred; da = np.linalg.norm(away, axis=1, keepdims=True) + 1e-9
            acc += p["w_pred"] * away / da * np.exp(-da / p["pred_r"]) * 4
        if extra_force is not None:
            state.update(pos=pos, vel=vel, idx=idx, t=t)
            acc += extra_force(state, t, rng)
        acc += rng.normal(0, p["noise"], acc.shape)
        if p["dims"] == 2: acc[:, 2] = 0
        an = np.linalg.norm(acc, axis=1, keepdims=True)
        acc = acc * np.minimum(1, p["max_acc"] / (an + 1e-9))
        vel = vel + acc * p["dt"]
        pos = pos + vel * p["dt"]
        if t % record_every == 0:
            frames.append((pos.copy(), vel.copy())); preds.append(pred.copy())
    return dict(frames=frames, preds=preds, params=p)

def metrics(sim, tail=0.5):
    """Order parameters over the last `tail` fraction of the run."""
    fr = sim["frames"]; fr = fr[int(len(fr) * (1 - tail)):]
    pol, mill, spread, spd_var, nn, wave = [], [], [], [], [], []
    for pos, vel in fr:
        v = vel / (np.linalg.norm(vel, axis=1, keepdims=True) + 1e-9)
        pol.append(np.linalg.norm(v.mean(0)))
        c = pos - pos.mean(0)
        m = np.cross(c, v); mn = np.linalg.norm(m.mean(0)) / (np.linalg.norm(c, axis=1).mean() + 1e-9)
        mill.append(np.linalg.norm((m / (np.linalg.norm(c, axis=1, keepdims=True) + 1e-9)).mean(0)))
        spread.append(np.linalg.norm(c, axis=1).mean())
        s = np.linalg.norm(vel, axis=1); spd_var.append(s.std() / (s.mean() + 1e-9))
        d2 = ((pos[:, None] - pos[None]) ** 2).sum(-1); np.fill_diagonal(d2, np.inf)
        nn.append(np.sqrt(d2.min(1)).mean())
        # density-wave proxy: correlation of speed fluctuation along flock axis
        wave.append(np.abs(np.corrcoef(c @ v.mean(0), s - s.mean())[0, 1]) if s.std() > 1e-6 else 0)
    pol = np.array(pol)
    return dict(
        polarization=float(pol.mean()), pol_fluct=float(pol.std()),
        milling=float(np.mean(mill)), spread=float(np.mean(spread)),
        speed_cv=float(np.mean(spd_var)), nn_dist=float(np.mean(nn)),
        wave=float(np.nan_to_num(np.mean(wave))),
        shape_change=float(np.std(spread) / (np.mean(spread) + 1e-9)),
    )

def random_search(base, space, score_fn, n=24, extra_force=None, seed=0, steps=None):
    """space: {param: (lo, hi)}. Returns sorted [(score, params, metrics)]."""
    rng = np.random.default_rng(seed); out = []
    for i in range(n):
        prm = dict(base)
        for kk, (lo, hi) in space.items():
            prm[kk] = float(rng.uniform(lo, hi)) if isinstance(lo, float) else int(rng.integers(lo, hi + 1))
        prm.setdefault("seed", i)
        if steps: prm["steps"] = steps
        sim = simulate(prm, extra_force)
        m = metrics(sim); out.append((float(score_fn(m)), prm, m))
    out.sort(key=lambda x: -x[0]); return out

def render_gif(sim, path, size=360, color=(20, 20, 30), bg=(235, 228, 215), trail=0,
               colors=None, title=None, every=1, fps=20, rot_speed=0.004):
    """Perspective-projected GIF with slow camera orbit. colors: optional (N,3) uint8."""
    fr = sim["frames"][::every]; imgs = []
    allp = np.concatenate([f[0] for f in fr[-20:]])
    scale = size * 0.42 / (np.percentile(np.abs(allp - allp.mean(0)), 98) + 1e-9)
    for i, (pos, vel) in enumerate(fr):
        a = i * rot_speed * every * 2
        R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        c = (pos - pos.mean(0)) @ R.T
        z = c[:, 2]; f = 1.0 / (1 + z * scale / size * 0.6 / 1.0 * 0.5)
        x = size / 2 + c[:, 0] * scale * f; y = size / 2 - c[:, 1] * scale * f
        im = Image.new("RGB", (size, size), bg); dr = ImageDraw.Draw(im)
        order = np.argsort(-z)
        for j in order:
            r = max(1.0, 1.8 * f[j])
            col = tuple(int(v) for v in colors[j]) if colors is not None else color
            dr.ellipse([x[j] - r, y[j] - r, x[j] + r, y[j] + r], fill=col)
        if sim["params"].get("w_pred", 0) > 0:
            pc = (sim["preds"][::every][i] - pos.mean(0)) @ R.T
            px, py = size / 2 + pc[0] * scale, size / 2 - pc[1] * scale
            dr.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(200, 40, 40))
        if title: dr.text((6, 6), title, fill=(60, 60, 60))
        imgs.append(im.convert("P", palette=Image.ADAPTIVE, colors=32))
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=int(1000 / fps), loop=0, optimize=True)
    return path
