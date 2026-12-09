"""JAX port of nca3d_trainer.py (same architecture/loss/pool/grad-norm), CPU-friendly.

usage: python nca3d_jax.py SPECIES OUT_DIR [iters] [size] [damage]
"""
import json, os, sys, time
import numpy as np
import jax, jax.numpy as jnp
import optax
from scipy.ndimage import rotate, zoom
import imageio.v2 as imageio

sys.path.insert(0, os.path.dirname(__file__))
from alpine_species import SPECIES, seed_pos


def kernels(C):
    I = np.zeros((3, 3, 3), np.float32); I[1, 1, 1] = 1
    sx = np.zeros_like(I); sx[1, 1, 0], sx[1, 1, 2] = -1, 1
    sy = np.zeros_like(I); sy[1, 0, 1], sy[1, 2, 1] = -1, 1
    sz = np.zeros_like(I); sz[0, 1, 1], sz[2, 1, 1] = -1, 1
    lap = -6 * I.copy()
    for idx in [(1, 1, 0), (1, 1, 2), (1, 0, 1), (1, 2, 1), (0, 1, 1), (2, 1, 1)]:
        lap[idx] = 1
    k = np.stack([I, sx, sy, sz, lap], -1)  # (3,3,3,5)
    # DHWIO depthwise: (3,3,3,1,5C), channel c -> outputs c*5..c*5+4
    return jnp.asarray(np.tile(k, (1, 1, 1, C))[:, :, :, None, :])


def init(key, C, H):
    k1, _ = jax.random.split(key)
    return dict(w1=jax.random.normal(k1, (5 * C, H)) * np.sqrt(2 / (5 * C)), b1=jnp.zeros(H),
                w2=jnp.zeros((H, C)), b2=jnp.zeros(C))


def alive(x):
    a = x[..., 3:4]
    m = jax.lax.reduce_window(a, -jnp.inf, jax.lax.max, (1, 3, 3, 3, 1), (1, 1, 1, 1, 1), "SAME")
    return m > 0.1


def make_step(C, fire):
    K = kernels(C)

    def step(p, x, key):
        pre = alive(x)
        xp = jnp.pad(x, ((0, 0), (1, 1), (1, 1), (1, 1), (0, 0)))
        c = xp[:, 1:-1, 1:-1, 1:-1]
        ax = xp[:, 1:-1, 1:-1, 2:] - xp[:, 1:-1, 1:-1, :-2]
        ay = xp[:, 1:-1, 2:, 1:-1] - xp[:, 1:-1, :-2, 1:-1]
        az = xp[:, 2:, 1:-1, 1:-1] - xp[:, :-2, 1:-1, 1:-1]
        lap = (xp[:, 1:-1, 1:-1, 2:] + xp[:, 1:-1, 1:-1, :-2] + xp[:, 1:-1, 2:, 1:-1] + xp[:, 1:-1, :-2, 1:-1]
               + xp[:, 2:, 1:-1, 1:-1] + xp[:, :-2, 1:-1, 1:-1] - 6 * c)
        y = jnp.concatenate([c, ax, ay, az, lap], -1)
        dx = jax.nn.relu(y @ p["w1"] + p["b1"]) @ p["w2"] + p["b2"]
        m = jax.random.uniform(key, x.shape[:-1] + (1,)) <= fire
        x = x + dx * m
        return x * (pre & alive(x))
    return step


def run(species, out, iters=400, S=16, C=16, H=48, batch=4, pool_n=64, smin=24, smax=36,
        lr=2e-3, fire=0.5, damage=0.0, seed=0):
    os.makedirs(out, exist_ok=True)
    tgt_np = SPECIES[species](S).astype(np.float32)
    tgt = jnp.asarray(tgt_np)
    sp = seed_pos(tgt_np)
    step = make_step(C, fire)

    def seed_state(n):
        x = np.zeros((n, S, S, S, C), np.float32)
        x[:, sp[0], sp[1], sp[2], 3:] = 1
        return x

    def rollout(p, x, key, n):
        def body(carry, k):
            return step(p, carry, k), None
        keys = jax.random.split(key, smax)
        # run smax steps but freeze after n (keeps one compiled graph)
        def body2(carry, inp):
            k, i = inp
            nx, _ = body(carry, k)
            return jnp.where(i < n, nx, carry), None
        x, _ = jax.lax.scan(body2, x, (keys, jnp.arange(smax)))
        return x

    def loss_fn(p, x, key, n):
        x = rollout(p, x, key, n)
        return jnp.mean((x[..., :4] - tgt) ** 2), x

    opt = optax.chain(optax.adam(optax.piecewise_constant_schedule(lr, {iters // 2: 0.3})))
    key = jax.random.PRNGKey(seed)
    params = init(key, C, H)
    ost = opt.init(params)

    @jax.jit
    def train_step(p, o, x, key, n):
        (l, x), g = jax.value_and_grad(loss_fn, has_aux=True)(p, x, key, n)
        g = jax.tree_util.tree_map(lambda t: t / (jnp.linalg.norm(t) + 1e-8), g)
        u, o = opt.update(g, o, p)
        return optax.apply_updates(p, u), o, x, l

    rng = np.random.default_rng(seed)
    pool = seed_state(pool_n)
    lin = np.linspace(-1, 1, S)
    Z, Y, X = np.meshgrid(lin, lin, lin, indexing="ij")
    t0 = time.time(); hist = []
    for it in range(iters):
        idx = rng.choice(pool_n, batch, replace=False)
        x = pool[idx].copy()
        l0 = ((x[..., :4] - tgt_np) ** 2).mean(axis=(1, 2, 3, 4))
        order = np.argsort(-l0)
        x[order[0]] = seed_state(1)[0]
        if damage > 0 and it > iters // 3:
            for b in order[1:]:
                if rng.random() < damage:
                    c = rng.uniform(-0.5, 0.5, 3); r = rng.uniform(0.2, 0.4)
                    x[b] *= (((Z - c[0]) ** 2 + (Y - c[1]) ** 2 + (X - c[2]) ** 2) > r * r)[..., None]
        key, sk = jax.random.split(key)
        n = int(rng.integers(smin, smax + 1))
        params, ost, xo, l = train_step(params, ost, jnp.asarray(x), sk, n)
        pool[idx] = np.asarray(xo)
        if it % 25 == 0 or it == iters - 1:
            hist.append(dict(iter=it, loss=float(l), iou=iou(np.asarray(xo), tgt_np), secs=round(time.time() - t0, 1)))
            print(species, json.dumps(hist[-1]), flush=True)

    # evaluation: grow, then 2x horizon stability
    jstep = jax.jit(step)
    x = jnp.asarray(seed_state(1)); frames = []
    for i in range(smax * 3):
        key, sk = jax.random.split(key)
        x = jstep(params, x, sk)
        if i == smax - 1:
            mid = np.asarray(x)
        if i % 3 == 0:
            frames.append(np.asarray(x[0]))
    fin = np.asarray(x)
    drift = float(((fin[..., :4] - mid[..., :4]) ** 2).mean())
    grown_iou = iou(mid, tgt_np); stab_iou = iou(fin, tgt_np)

    # renders
    target_turn = turntable(tgt_np)
    grown_turn = turntable(fin[0])
    growth = [render(f, 30) for f in frames]
    gif = growth + grown_turn
    imageio.mimsave(os.path.join(out, "growth.gif"), gif, duration=0.08, loop=0)
    sheet = np.concatenate([np.concatenate(target_turn[::6][:4], 1), np.concatenate(grown_turn[::6][:4], 1)], 0)
    imageio.imwrite(os.path.join(out, "target_vs_grown.png"), sheet)
    np.savez_compressed(os.path.join(out, "params.npz"), **{k: np.asarray(v) for k, v in params.items()})
    np.save(os.path.join(out, "grown_state.npy"), fin[0, ..., :4].astype(np.float16))
    m = dict(species=species, size=S, channels=C, hidden=H, params=int(sum(v.size for v in params.values())),
             iters=iters, damage=damage, final_loss=hist[-1]["loss"], train_iou=hist[-1]["iou"],
             grown_iou=round(grown_iou, 4), stability_iou=round(stab_iou, 4), stability_drift=round(drift, 6),
             wall_secs=round(time.time() - t0, 1))
    json.dump(dict(metrics=m, history=hist), open(os.path.join(out, "result.json"), "w"), indent=2)
    print("RESULT", json.dumps(m), flush=True)
    return m


def iou(x, t):
    a = x[..., 3] > 0.1; b = (t[..., 3] > 0.5)
    if a.ndim == 4:
        b = np.broadcast_to(b, a.shape)
    u = (a | b).sum()
    return round(float((a & b).sum() / u), 4) if u else 0.0


def render(vol, angle, up=12):
    """Front-to-back alpha composite of an (S,S,S,>=4) volume, z up, rotated about z."""
    v = np.clip(vol[..., :4], 0, 1)
    v = rotate(v, angle, axes=(1, 2), reshape=False, order=1)
    v = rotate(v, -20, axes=(0, 1), reshape=False, order=1)  # tilt toward viewer
    rgb, a = v[..., :3], np.clip(v[..., 3:4] * 1.5, 0, 1)
    # simple depth shading
    S = v.shape[1]
    shade = np.linspace(1.0, 0.55, S)[None, :, None, None]
    rgb = rgb / np.maximum(a, 1e-3) * shade
    out = np.zeros(v.shape[:1] + v.shape[2:3] + (3,)); T = np.ones(out.shape[:2] + (1,))
    for yi in range(S):  # y is depth
        ai = a[:, yi]; out += T * ai * np.clip(rgb[:, yi], 0, 1); T *= (1 - ai)
    out += T * np.array([0.93, 0.95, 0.98])
    img = (out[::-1] * 255).astype(np.uint8)
    return np.kron(img, np.ones((up, up, 1), np.uint8))


def turntable(vol, n=24):
    return [render(vol, a) for a in np.linspace(0, 360, n, endpoint=False)]


if __name__ == "__main__":
    a = sys.argv
    run(a[1], a[2], iters=int(a[3]) if len(a) > 3 else 400, S=int(a[4]) if len(a) > 4 else 20,
        damage=float(a[5]) if len(a) > 5 else 0.0)
