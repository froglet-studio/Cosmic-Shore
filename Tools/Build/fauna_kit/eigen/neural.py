#!/usr/bin/env python3
"""Neural eigenlifeforms: every lifeform as a learned code, and one network that draws any code's skin.

    python3 Tools/Build/fauna_kit/eigen/neural.py grids            # every lifeform's signed distance grid (cached)
    python3 Tools/Build/fauna_kit/eigen/neural.py train [hours]    # fit the codes and the decoder (checkpoints)
    python3 Tools/Build/fauna_kit/eigen/neural.py prior [minutes]  # the diffusion prior over the codes
    python3 Tools/Build/fauna_kit/eigen/neural.py export           # meshes, walks, newborns and numbers for the page

THE DATA. Every lifeform (space.py's 573 from the fauna kit and the alpine and reef flora, plus concepts.py's
mandelbulb flora, swarm bodies and fungi) becomes a signed distance grid, 128 samples a side, in a cube fitted to its
body. The body keeps the eigen frame (travel or growth axis along -z, heart or holdfast at the origin); the cube's
centre and size are kept, so the true size is not lost. Distance is clamped to a band round the skin (TRUNC), as
DeepSDF does: the far field says nothing about form.

THE MODEL. An auto-decoder (DeepSDF, Park et al. 2019) with a spatial decoder: each lifeform owns a code z of
ZDIM numbers, learned with the network. A small 3D convolutional decoder turns z into a 32-cube grid of features, and
an MLP reads the features at a point (trilinear) with the point's Fourier features and answers the signed distance
there. The feature grid gives local detail a single MLP cannot afford on a CPU; the one code per lifeform keeps a
space that can be walked, blended and sampled.

THE PRIOR. A denoising diffusion model (DDPM) over the codes, conditioned on concept, kind, element and growth stage,
samples new codes; the decoder draws them. See prior().
"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WORK = os.environ.get("EIGEN_WORK", "/tmp/eigen_neural")
RES = 128            # samples a side of each lifeform's distance grid
TRUNC = 0.1          # distances are clamped to +-TRUNC (the cube is [-1, 1])
FIT = 0.92           # the body's largest half-extent maps to this
os.makedirs(WORK, exist_ok=True)


# ---------------------------------------------------------------- data

def _records():
    """Every lifeform: metadata plus one geometry (mesh, sdf callable or voxels)."""
    import space as S
    import concepts as CO
    R = S.rows()
    out = []
    for r in R:
        out.append({"name": r["name"], "species": r["species"], "kind": r["kind"], "family": r["family"],
                    "concept": "Flora" if r["kind"] == "flora" else "Fauna", "element": r["element"], "stage": r["stage"],
                    "pose": None, "in_game": bool(r["in_game"]), "shipped": bool(r["shipped"]), "mesh": r["mesh"]})
    for r in CO.all_concepts():
        out.append({**r, "shipped": False})
    for r in out:     # the concept a lifeform is drawn from, for the prior's conditioning
        fam = r["family"]
        r["concept"] = ("Shipped fauna" if r.get("shipped") else "Untested-cell fauna" if "untested cell's fauna" in fam
                        else "Manta line" if "Manta" in fam else "Grown fauna" if r["kind"] == "fauna" and r["concept"] == "Fauna"
                        else "Alpine flora" if "Alpine" in fam else "Reef flora" if "Reef" in fam else r["concept"])
    return out


def _surface_points(v, t, n):
    v, t = np.asarray(v, float), np.asarray(t, int)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
    keep = area > 0
    a, b, c, area = a[keep], b[keep], c[keep], area[keep]
    rng = np.random.default_rng(0)
    i = rng.choice(len(area), n, p=area / area.sum())
    u, w = rng.random(n), rng.random(n)
    flip = u + w > 1
    u[flip], w[flip] = 1 - u[flip], 1 - w[flip]
    return a[i] + u[:, None] * (b[i] - a[i]) + w[:, None] * (c[i] - a[i])


def _grid_points(c, s):
    lin = (np.arange(RES) + 0.5) / RES * 2 - 1
    X, Y, Z = np.meshgrid(lin, lin, lin, indexing="ij")
    G = np.stack([X, Y, Z], -1).reshape(-1, 3)
    return G, G / s + c         # normalized, world


def _udf(P):
    """Unsigned distance on the grid to points P: a distance transform of the voxels the points fall in gives it to
    half a voxel everywhere; within three voxels of the skin it is measured exactly against the points."""
    from scipy import ndimage
    from scipy.spatial import cKDTree
    vox = 2.0 / RES
    ijk = np.clip(((P + 1) / vox).astype(int), 0, RES - 1)
    hit = np.zeros((RES, RES, RES), bool)
    hit[ijk[:, 0], ijk[:, 1], ijk[:, 2]] = True
    udf = ndimage.distance_transform_edt(~hit) * vox
    near = udf < 3 * vox
    G, _ = _grid_points(np.zeros(3), 1.0)
    d, _ = cKDTree(P).query(G[near.ravel()], k=1)
    udf[near] = d
    return np.minimum(udf, 4 * TRUNC)


def _sdf_from_udf(udf):
    """Signed from unsigned on the grid: the voxels the outside can reach without crossing the skin (within TAU of it)
    are outside; the rest is inside, its depth the distance to the outside."""
    from scipy import ndimage
    vox = 2.0 / RES
    tau = 0.6 * vox
    free = udf > tau
    lab, _ = ndimage.label(free)
    edge = np.unique(np.concatenate([lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]))
    outside = np.isin(lab, edge[edge > 0])
    depth = ndimage.distance_transform_edt(~outside) * vox
    return np.where(outside, udf - tau, -depth)


def _grid_one(i):
    os.environ["OMP_NUM_THREADS"] = "1"
    r = _G[i]
    from scipy.spatial import cKDTree
    if "mesh" in r or "vox" in r:
        if "vox" in r:
            import surface as SF
            occ = r["vox"]
            F = np.pad(1.0 - occ.astype(float), 1, constant_values=1.0)
            v, t = SF.surface_net(F, 0.5)
            v = v - 1.0
            _, world, z0 = r["vox_map"]
            n = occ.shape[0]
            v = np.stack([(v[:, 2] + 0.5) / n * world - world / 2, (v[:, 1] + 0.5) / n * world - world / 2, -((v[:, 0] + 0.5 - z0) / n * world)], 1)
        else:
            v, t = r["mesh"]
        v = np.asarray(v, float)
        if len(v) < 4:
            return i, None
        lo, hi = v.min(0), v.max(0)
        c = (lo + hi) / 2
        s = FIT / max((hi - lo).max() / 2, 1e-6)
        G, W = _grid_points(c, s)
        P = (_surface_points(v, t, 400000) - c) * s
        udf = _udf(P)
        sdf = _sdf_from_udf(udf)
    else:
        lo, hi = r["lo"], r["hi"]
        c = (lo + hi) / 2
        s = FIT / max((hi - lo).max() / 2, 1e-6)
        G, W = _grid_points(c, s)
        sdf = (r["sdf"](W) * s).reshape(RES, RES, RES)
    q = np.round(np.clip(sdf / TRUNC, -1, 1) * 127).astype(np.int8)
    np.save(os.path.join(WORK, "grids", f"{i:04d}.npy"), q)
    return i, {"c": [float(x) for x in c], "s": float(s), "inside": float((q < 0).mean())}


_G = []


def grids():
    from multiprocessing import get_context
    os.makedirs(os.path.join(WORK, "grids"), exist_ok=True)
    _G[:] = _records()
    t0 = time.time()
    with get_context("fork").Pool(os.cpu_count() or 2) as pool:
        got = pool.map(_grid_one, range(len(_G)), chunksize=1)
    meta = []
    for i, m in got:
        r = _G[i]
        if m is None:
            continue
        meta.append({"i": i, **{k: r.get(k) for k in ("name", "species", "kind", "family", "concept", "element", "stage", "pose", "in_game", "shipped")},
                     "frame": r.get("frame"), **m})
    with open(os.path.join(WORK, "meta.json"), "w") as f:
        json.dump(meta, f)
    print(len(meta), "grids in", round(time.time() - t0), "s;", sum(1 for m in meta if m["inside"] < 1e-4), "with no inside")


# ---------------------------------------------------------------- model

ZDIM = 256
HOLD = 0.05          # share of lifeforms never trained on: the decoder is judged on drawing them from a fitted code


def build_model():
    import torch
    import torch.nn as nn
    import torch.nn.functional as Fn

    class Decoder(nn.Module):
        # Sized to be drawn in a browser: the grid half is ~0.25 GFLOP per lifeform (JavaScript), the point half ~60k
        # multiply-adds per point (a WebGL shader over a 64-cube).
        def __init__(self, zdim=ZDIM, ch=16, nf=6, width=160):
            super().__init__()
            self.fc = nn.Linear(zdim, 128 * 4 * 4 * 4)
            self.up = nn.Sequential(
                nn.ConvTranspose3d(128, 64, 4, 2, 1), nn.GELU(),
                nn.ConvTranspose3d(64, 32, 4, 2, 1), nn.GELU(),
                nn.ConvTranspose3d(32, ch, 4, 2, 1))
            self.freq = nn.Parameter(torch.pi * 2.0 ** torch.arange(nf).float(), requires_grad=False)
            self.zp = nn.Linear(zdim, 64)
            inn = ch + 3 + 6 * nf + 64
            self.mlp = nn.Sequential(nn.Linear(inn, width), nn.GELU(), nn.Linear(width, width), nn.GELU(),
                                     nn.Linear(width, width), nn.GELU(), nn.Linear(width, 1))

        def grid(self, z):
            return self.up(Fn.gelu(self.fc(z)).view(-1, 128, 4, 4, 4))        # (B, ch, 32, 32, 32)

        def forward(self, z, x, G=None):
            """z: (B, ZDIM); x: (B, P, 3) in [-1, 1] -> signed distance (B, P)."""
            G = self.grid(z) if G is None else G
            g = x.flip(-1).view(x.shape[0], -1, 1, 1, 3)                          # grid_sample wants (z, y, x) for (D, H, W)
            f = Fn.grid_sample(G, g, mode="bilinear", align_corners=False).view(G.shape[0], G.shape[1], -1).transpose(1, 2)
            xf = x[..., None] * self.freq
            pe = torch.cat([x, torch.sin(xf).flatten(-2), torch.cos(xf).flatten(-2)], -1)
            zz = self.zp(z)[:, None, :].expand(-1, x.shape[1], -1)
            return self.mlp(torch.cat([f, pe, zz], -1)).squeeze(-1)
    return Decoder()


def _load_data():
    meta = json.load(open(os.path.join(WORK, "meta.json")))
    Q = np.stack([np.load(os.path.join(WORK, "grids", f"{m['i']:04d}.npy")) for m in meta])
    return meta, Q


def _split(meta):
    rng = np.random.default_rng(11)
    hold = set()
    for m in meta:            # held out: a random few, never a shipped creature (they are what the space must draw)
        if not m.get("shipped") and rng.random() < HOLD:
            hold.add(m["i"])
    return [k for k, m in enumerate(meta) if m["i"] not in hold], [k for k, m in enumerate(meta) if m["i"] in hold]


def _sampler(Q):
    """Training points for a batch of lifeforms: half within a voxel or two of the skin, half anywhere in the cube;
    each target is the grid read trilinearly there."""
    import torch
    import torch.nn.functional as Fn
    near = [np.flatnonzero(np.abs(q.ravel().astype(np.int16)) < 40) for q in Q]
    vox = 2.0 / RES
    rng = np.random.default_rng()

    def batch(ix, P):
        xs = []
        for k in ix:
            n = near[k]
            m = P * 2 // 3
            pick = n[rng.integers(0, len(n), m)] if len(n) else rng.integers(0, RES ** 3, m)
            ijk = np.stack(np.unravel_index(pick, (RES, RES, RES)), 1)
            a = (ijk + rng.random((m, 3))) * vox - 1 + rng.normal(0, 0.004, (m, 3))
            b = rng.uniform(-1, 1, (P - m, 3))
            xs.append(np.concatenate([a, b]))
        x = torch.tensor(np.clip(np.stack(xs), -1, 1), dtype=torch.float32)
        g = torch.tensor(Q[ix].astype(np.float32) / 127 * TRUNC)[:, None]
        y = Fn.grid_sample(g, x.flip(-1).view(len(ix), -1, 1, 1, 3), mode="bilinear", align_corners=False).view(len(ix), -1)
        return x, y
    return batch


def train(hours=1.0, B=16, P=4096, resume=True):
    import torch
    torch.set_num_threads(os.cpu_count() or 4)
    meta, Q = _load_data()
    tr, ho = _split(meta)
    dec = build_model()
    codes = torch.nn.Embedding(len(meta), ZDIM)
    torch.nn.init.normal_(codes.weight, 0, 0.01)
    opt = torch.optim.Adam([{"params": dec.parameters(), "lr": 5e-4}, {"params": codes.parameters(), "lr": 2e-3}])
    ck = os.path.join(WORK, "ckpt.pt")
    step, log = 0, []
    if resume and os.path.exists(ck):
        st = torch.load(ck)
        dec.load_state_dict(st["dec"]); codes.load_state_dict(st["codes"]); opt.load_state_dict(st["opt"])
        step, log = st["step"], st["log"]
    batch = _sampler(Q)
    t0, last = time.time(), time.time()
    rng = np.random.default_rng(step)
    run = 0.0
    while time.time() - t0 < hours * 3600:
        ix = rng.choice(tr, B, replace=False)
        x, y = batch(ix, P)
        z = codes(torch.tensor(ix))
        pred = dec(z, x)
        w = 1.0 + 4.0 * (y.abs() < 0.02)                       # the skin matters most
        loss = (w * (pred.clamp(-TRUNC, TRUNC) - y).abs()).mean() / TRUNC + 1e-4 * (z ** 2).sum(1).mean()
        opt.zero_grad(); loss.backward(); opt.step()
        step += 1
        run = 0.98 * run + 0.02 * float(loss) if step > 1 else float(loss)
        if step % 2000 == 0:
            for g_ in opt.param_groups:
                g_["lr"] *= 0.85
        if time.time() - last > float(os.environ.get("CK_SEC", 600)) or time.time() - t0 >= hours * 3600:
            log.append({"step": step, "loss": round(run, 5), "t": round(time.time() - t0)})
            torch.save({"dec": dec.state_dict(), "codes": codes.state_dict(), "opt": opt.state_dict(), "step": step, "log": log,
                        "train": tr, "hold": ho}, ck)
            print(f"step {step} loss {run:.4f} {(time.time() - t0) / 60:.0f} min", flush=True)
            last = time.time()
    return dec, codes


def load(ck=None):
    import torch
    st = torch.load(ck or os.path.join(WORK, "ckpt.pt"))
    dec = build_model()
    dec.load_state_dict(st["dec"])
    dec.eval()
    return dec, st["codes"]["weight"].detach().clone(), st


def decode(dec, z, res=64, chunk=65536):
    """A code -> its signed distance on a res-cube (numpy), drawn by the decoder."""
    import torch
    lin = (torch.arange(res).float() + 0.5) / res * 2 - 1
    X = torch.stack(torch.meshgrid(lin, lin, lin, indexing="ij"), -1).view(1, -1, 3)
    z = torch.as_tensor(z, dtype=torch.float32).view(1, -1)
    with torch.no_grad():
        G = dec.grid(z)
        out = torch.cat([dec(z, X[:, i:i + chunk], G) for i in range(0, X.shape[1], chunk)], 1)
    return out.view(res, res, res).numpy()


def mesh_of(sdf):
    import surface as SF
    v, t = SF.surface_net(sdf, 0.0)
    if len(v):
        v = (v + 0.5) / sdf.shape[0] * 2 - 1
    return v, t


def fit_code(dec, q, steps=200, P=4096):
    """A lifeform the decoder never saw: its code found by gradient descent with the decoder frozen (DeepSDF's test)."""
    import torch
    batch = _sampler(q[None])
    z = torch.zeros(1, ZDIM, requires_grad=True)
    opt = torch.optim.Adam([z], 5e-3)
    for _ in range(steps):
        x, y = batch(np.array([0]), P)
        loss = (dec(z, x).clamp(-TRUNC, TRUNC) - y).abs().mean() / TRUNC + 1e-4 * (z ** 2).sum()
        opt.zero_grad(); loss.backward(); opt.step()
    return z.detach()[0]


# ---------------------------------------------------------------- the prior

CONCEPTS = ["Shipped fauna", "Untested-cell fauna", "Manta line", "Grown fauna", "Swarm bodies", "Alpine flora",
            "Mandelbulb flora", "Reef flora", "Fungi"]
ELEMS = ["Time", "Charge", "Mass", "Space", None]


def condition(m):
    """A lifeform's labels as the prior's condition: concept, element, growth stage, and a pose flag."""
    v = np.zeros(len(CONCEPTS) + len(ELEMS) + 2, np.float32)
    v[CONCEPTS.index(m["concept"]) if m["concept"] in CONCEPTS else 0] = 1
    v[len(CONCEPTS) + ELEMS.index(m["element"] if m["element"] in ELEMS else None)] = 1
    v[-2] = m["stage"] if m["stage"] is not None else 1.0
    v[-1] = 1.0 if m.get("pose") not in (None, "rest") else 0.0
    return v


def build_prior(cdim, zdim=ZDIM, width=512, depth=4):
    import torch
    import torch.nn as nn

    class Block(nn.Module):
        def __init__(self):
            super().__init__()
            self.n = nn.LayerNorm(width)
            self.f = nn.Sequential(nn.Linear(width, width * 2), nn.GELU(), nn.Linear(width * 2, width))

        def forward(self, h):
            return h + self.f(self.n(h))

    class Denoiser(nn.Module):
        """Predicts the noise in a noised code, given the step and the labels (dropped 15% of the time, so sampling
        can be steered by classifier-free guidance)."""
        def __init__(self):
            super().__init__()
            self.inp = nn.Linear(zdim, width)
            self.t = nn.Sequential(nn.Linear(64, width), nn.GELU(), nn.Linear(width, width))
            self.c = nn.Sequential(nn.Linear(cdim, width), nn.GELU(), nn.Linear(width, width))
            self.blocks = nn.ModuleList([Block() for _ in range(depth)])
            self.out = nn.Sequential(nn.LayerNorm(width), nn.Linear(width, zdim))

        def forward(self, x, t, c):
            f = torch.exp(torch.linspace(0, math.log(1000), 32))[None] * t[:, None]
            te = torch.cat([torch.sin(f), torch.cos(f)], 1)
            h = self.inp(x) + self.t(te) + self.c(c)
            for b in self.blocks:
                h = b(h)
            return self.out(h)
    return Denoiser()


T_STEPS = 200


def _sched():
    import torch
    s = 0.008
    t = torch.linspace(0, 1, T_STEPS + 1)
    ab = torch.cos((t + s) / (1 + s) * math.pi / 2) ** 2
    ab = ab / ab[0]
    beta = (1 - ab[1:] / ab[:-1]).clamp(max=0.999)
    return beta, torch.cumprod(1 - beta, 0)


def prior(minutes=20.0):
    import torch
    torch.set_num_threads(os.cpu_count() or 4)
    meta = json.load(open(os.path.join(WORK, "meta.json")))
    dec, Z, st = load()
    tr = st["train"]
    mu, sd = Z[tr].mean(0), Z[tr].std(0) + 1e-6
    X = ((Z[tr] - mu) / sd)
    Cn = torch.tensor(np.stack([condition(meta[k]) for k in tr]))
    net = build_prior(Cn.shape[1])
    opt = torch.optim.AdamW(net.parameters(), 3e-4, weight_decay=1e-4)
    beta, ab = _sched()
    t0, step, run = time.time(), 0, None
    while time.time() - t0 < minutes * 60:
        ix = torch.randint(0, len(X), (256,))
        x0, c = X[ix], Cn[ix].clone()
        c[torch.rand(len(c)) < 0.15] = 0
        t = torch.randint(0, T_STEPS, (len(ix),))
        e = torch.randn_like(x0)
        a = ab[t][:, None]
        loss = ((net(a.sqrt() * x0 + (1 - a).sqrt() * e, t.float() / T_STEPS, c) - e) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()
        step += 1
        run = float(loss) if run is None else 0.99 * run + 0.01 * float(loss)
        if step % 1000 == 0:
            print(f"prior step {step} loss {run:.4f}", flush=True)
    torch.save({"net": net.state_dict(), "mu": mu, "sd": sd, "cdim": Cn.shape[1], "loss": run, "steps": step}, os.path.join(WORK, "prior.pt"))
    return net


def sample(net, P, c, n=1, guide=2.0, seed=0):
    """New codes from the prior for condition c (or a mix of conditions), DDPM ancestral sampling with guidance."""
    import torch
    g = torch.Generator().manual_seed(seed)
    beta, ab = _sched()
    c = torch.as_tensor(np.asarray(c, np.float32))
    c = c.view(1, -1).expand(n, -1) if c.dim() == 1 else c          # one condition for all, or one per row
    n = len(c)
    x = torch.randn(n, ZDIM, generator=g)
    with torch.no_grad():
        for t in range(T_STEPS - 1, -1, -1):
            tt = torch.full((n,), t / T_STEPS)
            e = (1 + guide) * net(x, tt, c) - guide * net(x, tt, torch.zeros_like(c))
            a, b = ab[t], beta[t]
            ap = ab[t - 1] if t > 0 else torch.tensor(1.0)
            x0 = ((x - (1 - a).sqrt() * e) / a.sqrt()).clamp(-4, 4)     # the clean code it points at, kept in range
            x = ap.sqrt() * b / (1 - a) * x0 + (1 - b).sqrt() * (1 - ap) / (1 - a) * x
            if t > 0:
                x = x + (b * (1 - ap) / (1 - a)).sqrt() * torch.randn(x.shape, generator=g)
    return x * P["sd"] + P["mu"]


# ---------------------------------------------------------------- reading the space

def tsne(X, perp=30.0, iters=900, seed=0):
    """A plain t-SNE (van der Maaten and Hinton 2008) for the map: the codes laid flat so neighbours stay neighbours."""
    rng = np.random.default_rng(seed)
    X = np.asarray(X, float)
    n = len(X)
    D2 = ((X[:, None] - X[None]) ** 2).sum(-1)
    P = np.zeros((n, n))
    target = math.log(perp)
    for i in range(n):
        lo, hi, beta = 1e-20, 1e20, 1.0
        d = np.delete(D2[i], i)
        for _ in range(60):
            p = np.exp(-(d - d.min()) * beta)
            sp = p.sum()
            H = math.log(sp) + beta * (d - d.min()) @ p / sp
            if abs(H - target) < 1e-4:
                break
            if H > target:
                lo = beta
                beta = beta * 2 if hi == 1e20 else (beta + hi) / 2
            else:
                hi = beta
                beta = (beta + lo) / 2
        P[i, np.arange(n) != i] = p / sp
    P = (P + P.T) / (2 * n)
    Y = rng.normal(0, 1e-4, (n, 2))
    V = np.zeros_like(Y)
    for it in range(iters):
        ex = 12.0 if it < 200 else 1.0
        d = ((Y[:, None] - Y[None]) ** 2).sum(-1)
        Q = 1 / (1 + d)
        np.fill_diagonal(Q, 0)
        Qn = Q / Q.sum()
        G = 4 * (((ex * P - Qn) * Q)[:, :, None] * (Y[:, None] - Y[None])).sum(1)
        V = (0.5 if it < 250 else 0.8) * V - 200.0 * G
        Y += V
        Y -= Y.mean(0)
    return Y


def features_of(sdf):
    """Shape numbers of a decoded body: how long it is for its girth, how much skin for its bulk, how solid,
    and whether it is in one piece."""
    from scipy import ndimage
    occ = sdf < 0
    n = occ.sum()
    if n < 8:
        return None
    idx = np.argwhere(occ).astype(float)
    ev = np.sort(np.linalg.eigvalsh(np.cov(idx.T) + 1e-6 * np.eye(3)))[::-1]
    surf = (occ & ~ndimage.binary_erosion(occ)).sum()
    lab, k = ndimage.label(occ)
    big = np.bincount(lab.ravel())[1:].max() if k else 0
    return {"elong": float(math.log(math.sqrt(ev[0] / max(ev[2], 1e-6)))), "skin": float(surf / n ** (2 / 3)),
            "fill": float(n / occ.size), "whole": float(big / n)}


AXIS_NAMES = {      # written by hand from the axis montages (neural.py montage 1 8, 9 16), checkpoint at step 25,039
    0: ["slight and slender", "massive, mouth agape"],
    1: ["one smooth hull", "branching colony growth"],
    2: ["long stalk, heads apart", "compact bell"],
    3: ["finned dart", "flat broad wings"],
    4: ["limbs splayed wide", "tufted and fuzzy"],
    5: ["cupped, four-lobed", "sleek, upright fin"],
    6: ["clumped cushion", "reaching, poised"],
    7: ["thicket of fronds", "clean four-point star"],
    8: ["coiled and low-slung", "tall cross, wings raised"],
    9: ["one plain lobe", "heads struck forward"],
    10: ["waisted, legs tucked", "rounded tuft"],
    11: ["scattered jaws", "one smooth spindle"],
    12: ["knotted coils", "long ribbon"],
    13: ["wrapped around itself", "lean four-legged runner"],
    14: ["blocky school", "trailing tufts"],
    15: ["upright moss shoots", "sinuous swimmer"],
}


def axes(Z, tr, meta, k=16):
    """The main directions of the codes (PCA over the trained ones), with the lifeforms at either end."""
    X = Z[tr]
    mu = X.mean(0)
    U, S, Vt = np.linalg.svd(X - mu, full_matrices=False)
    sd = S / math.sqrt(len(X) - 1)
    var = sd ** 2 / (sd ** 2).sum()
    A = (Z - mu) @ Vt[:k].T
    out = []
    for a in range(k):
        o = np.argsort(A[:, a])
        lo = [meta[i]["name"] for i in o[:4]]
        hi = [meta[i]["name"] for i in o[::-1][:4]]
        out.append({"name": AXIS_NAMES.get(a, [f"axis {a + 1} low", f"axis {a + 1} high"]), "sd": float(sd[a]), "var": float(var[a]), "lo": lo, "hi": hi})
    return mu, Vt[:k], A, out


def montage(a, b, out="/tmp/ef/naxes.png"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    meta = json.load(open(os.path.join(WORK, "meta.json")))
    dec, Z, st = load()
    Zn = Z.numpy()
    mu, V, A, ax = axes(Zn, st["train"], meta)
    rows = list(range(a - 1, b))
    fig, axs = plt.subplots(len(rows), 4, figsize=(16, 3.6 * len(rows)), facecolor="#0b1424")
    for r_, k in enumerate(rows):
        for c_, (sg, view) in enumerate([(-2, (2, 1)), (-2, (0, 1)), (2, (2, 1)), (2, (0, 1))]):
            z = mu + sg * ax[k]["sd"] * V[k]
            v, t = mesh_of(decode(dec, z, 56))
            A_ = axs[r_][c_]
            A_.set_facecolor("#0b1424")
            if len(t):
                A_.triplot(v[:, view[0]], v[:, view[1]], t, lw=0.1, color="#ff8a7a" if sg < 0 else "#5fe3ff")
            A_.set_xlim(-1, 1); A_.set_ylim(-1, 1); A_.set_aspect("equal"); A_.axis("off")
            A_.set_title(f"axis {k + 1} {'-' if sg < 0 else '+'}2sd {'side' if view == (2, 1) else 'front'}", color="w", fontsize=9)
    fig.savefig(out, dpi=45)
    for k in rows:
        print(k + 1, f"{100 * ax[k]['var']:.1f}%", "low:", ", ".join(ax[k]["lo"]), "| high:", ", ".join(ax[k]["hi"]))
    print(out)


# ---------------------------------------------------------------- exploring: quality-diversity search

def explore(dec, net, P, Z, tr, evals=1500, seed=3):
    """MAP-Elites (Mouret and Clune 2015) over the codes: a 10 x 10 archive of decoded bodies (48-cube) by how elongated they are
    and how much skin they carry for their bulk; a cell keeps the most plausible body (lowest denoising error under
    the prior) that is in one piece and stands apart from every lifeform it was learned from."""
    import torch
    rng = np.random.default_rng(seed)
    Zt = Z[tr]
    spread = float(np.median(np.linalg.norm(Zt[:, None] - Zt[None], axis=-1)[np.triu_indices(len(Zt), 1)]))
    beta, ab = _sched()

    def plaus(z):
        x = ((torch.as_tensor(z, dtype=torch.float32) - P["mu"]) / P["sd"]).view(1, -1).expand(16, -1)
        g = torch.Generator().manual_seed(0)
        t = torch.linspace(10, T_STEPS - 10, 16).long()
        e = torch.randn(x.shape, generator=g)
        a = ab[t][:, None]
        with torch.no_grad():
            return float(((net(a.sqrt() * x + (1 - a).sqrt() * e, t.float() / T_STEPS, torch.zeros(16, P["cdim"])) - e) ** 2).mean())

    FR = 48                                            # decode size for judging; thin bodies vanish at 32
    ref = [features_of(decode(dec, Z[k], FR)) for k in rng.choice(tr, min(60, len(tr)), replace=False)]
    ref = [f for f in ref if f]
    fl = np.array([f["fill"] for f in ref]); wh = np.array([f["whole"] for f in ref])
    el = np.array([f["elong"] for f in ref]); sk = np.array([f["skin"] for f in ref])
    FILL = (0.5 * np.percentile(fl, 5), 2.0 * np.percentile(fl, 95))      # bounds read from the real lifeforms
    WHOLE = min(0.85, float(np.percentile(wh, 20)))
    E1 = (float(np.percentile(el, 2)), float(np.percentile(el, 98)) + 1e-6)
    E2 = (float(np.percentile(sk, 2)), float(np.percentile(sk, 98)) + 1e-6)
    print("explore bounds: fill", np.round(FILL, 5), "whole", round(WHOLE, 2), "elong", np.round(E1, 2), "skin", np.round(E2, 1), flush=True)
    arch = {}
    tried = 0

    def judge(z, how):
        nonlocal tried
        tried += 1
        f = features_of(decode(dec, z, FR))
        if f is None or f["whole"] < WHOLE or not (FILL[0] < f["fill"] < FILL[1]):
            return
        d = float(np.min(np.linalg.norm(Zt - z, axis=1)))
        if d < 0.25 * spread:
            return
        i = int(np.clip((f["elong"] - E1[0]) / (E1[1] - E1[0]) * 10, 0, 9))
        j = int(np.clip((f["skin"] - E2[0]) / (E2[1] - E2[0]) * 10, 0, 9))
        q = plaus(z)
        if (i, j) not in arch or q < arch[(i, j)]["q"]:
            arch[(i, j)] = {"z": np.asarray(z, np.float32), "q": q, "f": f, "how": how, "dist": d / spread}
    C = np.zeros((120, P["cdim"]), np.float32)
    C[np.arange(120), rng.integers(0, len(CONCEPTS), 120)] = 1
    C[np.arange(120), len(CONCEPTS) + rng.integers(0, len(ELEMS), 120)] = 1
    C[:, -2] = 1.0
    for z in sample(net, P, C, guide=1.0, seed=int(rng.integers(1 << 30))).numpy():   # one batched draw
        judge(z, "sampled from the prior")
    while tried < evals and arch:
        keys = list(arch)
        a = arch[keys[rng.integers(len(keys))]]["z"]
        if rng.random() < 0.5:
            b = arch[keys[rng.integers(len(keys))]]["z"]
            t = rng.uniform(0.2, 0.8)
            z = (1 - t) * a + t * b
            how = "a cross of two explorers"
        else:
            z = a.copy()
            how = "a mutation of an explorer"
        z = z + rng.normal(0, 0.25, len(z)).astype(np.float32) * Zt.std(0)
        judge(z, how)
    return arch, tried, spread


def _draw(dec, net, P, c, seed, n=12, guide=2.0):
    """The most whole of n prior draws for one condition: a single draw is often scattered fragments."""
    zs = sample(net, P, np.repeat(np.asarray(c, np.float32)[None], n, 0), guide=guide, seed=seed).numpy()
    best, bs = zs[0], -1.0
    for z in zs:
        f = features_of(decode(dec, z, 48))
        if f is None or not (1e-4 < f["fill"] < 0.15):
            continue
        if f["whole"] > bs:
            best, bs = z, f["whole"]
    return best


def _born_conditions(cdim):
    """The conditions behind the first two newborn sets, in their order: (condition, name, how, short, seed)."""
    out = []
    for ci, cn in enumerate(CONCEPTS):
        for e_i, el in enumerate(["Time", "Charge", "Mass"]):
            c = np.zeros(cdim, np.float32); c[ci] = 1; c[len(CONCEPTS) + ELEMS.index(el)] = 1; c[-2] = 1.0
            if cn in ("Reef flora", "Fungi"):
                c[len(CONCEPTS):len(CONCEPTS) + len(ELEMS)] = 0; c[len(CONCEPTS) + ELEMS.index(None)] = 1
            out.append((0, c, f"New {cn.lower()} {e_i + 1}", f"Sampled from the prior asked for {cn.lower()}" + ("" if cn in ("Reef flora", "Fungi") else f" in its {el} form") + "; the most whole of 12 draws.", cn, 100 + 7 * ci + e_i))
    pairs = [("Shipped fauna", "Mandelbulb flora"), ("Swarm bodies", "Fungi"), ("Manta line", "Reef flora"), ("Untested-cell fauna", "Alpine flora"),
             ("Shipped fauna", "Swarm bodies"), ("Grown fauna", "Fungi"), ("Mandelbulb flora", "Reef flora"), ("Manta line", "Swarm bodies"), ("Alpine flora", "Fungi")]
    for pi, (a_, b_) in enumerate(pairs):
        c = np.zeros(cdim, np.float32); c[CONCEPTS.index(a_)] = 0.5; c[CONCEPTS.index(b_)] = 0.5; c[len(CONCEPTS)] = 1; c[-2] = 1.0
        for r_ in range(2):
            out.append((1, c, f"{a_.split()[0]} × {b_.split()[0]} {r_ + 1}", f"Sampled from the prior asked for half {a_.lower()} and half {b_.lower()}; the most whole of 12 draws.", f"{a_} × {b_}", 500 + 11 * pi + r_))
    return out


def reborn(path):
    """Redraw the first two newborn sets of an existing export (codes from the file, decoder and prior from WORK)."""
    import base64
    import torch
    torch.set_num_threads(os.cpu_count() or 4)
    d = json.load(open(path))
    dec, _, _ = load()
    pr = torch.load(os.path.join(WORK, "prior.pt"))
    net = build_prior(pr["cdim"]); net.load_state_dict(pr["net"]); net.eval()
    P = {"mu": pr["mu"], "sd": pr["sd"], "cdim": pr["cdim"]}
    Z = np.frombuffer(base64.b64decode(d["codes"]), np.float16).astype(np.float32).reshape(-1, ZDIM)
    BZ = np.frombuffer(base64.b64decode(d["born_codes"]), np.float16).astype(np.float32).reshape(-1, ZDIM).copy()
    med = np.median(np.linalg.norm(Z - Z.mean(0), axis=1))
    for i, (_, c, name, how, short, seed) in enumerate(_born_conditions(pr["cdim"])):
        z = _draw(dec, net, P, c, seed)
        dd = np.linalg.norm(Z - z, axis=1); k = int(np.argmin(dd))
        d["born"][i] = {"name": name, "how": how, "short": short, "near": d["meta"][k]["name"], "dist": float(dd[k] / med)}
        BZ[i] = z
    d["born_codes"] = _f16(BZ)
    json.dump(d, open(path, "w"), separators=(",", ":"))
    print("redrew", i + 1, "newborns in", path)


# ---------------------------------------------------------------- export

def _f16(a):
    import base64
    return base64.b64encode(np.ascontiguousarray(np.asarray(a, np.float32).astype(np.float16)).tobytes()).decode()


def _q8rows(a):
    import base64
    a = np.asarray(a, np.float32)
    sc = np.abs(a).max(1) / 127 + 1e-12
    q = np.round(a / sc[:, None]).astype(np.int8)
    return {"q8": base64.b64encode(q.tobytes()).decode(), "scale": _f16(sc), "shape": list(a.shape)}


def _chamfer_pct(A, B, L):
    from scipy.spatial import cKDTree
    if not len(A) or not len(B):
        return None
    return 100 * 0.5 * (cKDTree(B).query(A)[0].mean() + cKDTree(A).query(B)[0].mean()) / L


def export(path):
    import base64
    import torch
    import space as S
    torch.set_num_threads(os.cpu_count() or 4)
    meta = json.load(open(os.path.join(WORK, "meta.json")))
    dec, Zt, st = load()
    Z = Zt.numpy().copy()
    tr, ho = st["train"], st["hold"]
    _, Q = _load_data()
    t0 = time.time()
    for k in ho:                       # the never-trained: codes fitted with the decoder frozen
        Z[k] = fit_code(dec, Q[k], steps=int(os.environ.get("FIT_STEPS", 200))).numpy()
    print('fitted', len(ho), 'held-out codes in', round(time.time() - t0), 's', flush=True)
    pr = torch.load(os.path.join(WORK, "prior.pt"))
    net = build_prior(pr["cdim"]); net.load_state_dict(pr["net"]); net.eval()
    P = {"mu": pr["mu"], "sd": pr["sd"], "cdim": pr["cdim"]}
    # --- detail: decoded (128-cube) against the source body; shipped ones against their game mesh, as the PCA page measured
    R = {r["name"]: r for r in S.rows()}
    pca = json.load(open("/tmp/eigenlifeforms.json"))["err"] if os.path.exists("/tmp/eigenlifeforms.json") else None
    items, rows_ship = {}, []
    import surface as SF
    probe = [k for k, m in enumerate(meta) if m.get("shipped") and m["element"] == "Time"] + ho
    rng = np.random.default_rng(5)
    probe += list(rng.choice(tr, int(os.environ.get("PROBES", 40)), replace=False))
    trained_err, held_err = [], []
    for k in probe:
        m = meta[k]
        v, t = mesh_of(decode(dec, Z[k], int(os.environ.get("PROBE_RES", 96))))
        world = v / m["s"] + np.array(m["c"])
        if m["name"] in R:
            src = SF.surface_points([R[m["name"]]["mesh"]], 0.004 * R[m["name"]]["L"])
            L = R[m["name"]]["L"]
        else:
            q = Q[k].astype(float) / 127
            sv, stt = mesh_of(q)
            src = sv / m["s"] + np.array(m["c"])
            L = float(np.ptp(src, axis=0).max())
        e = _chamfer_pct(world, src, L)
        if e is None:
            continue
        items[m["name"]] = round(e, 2)
        (held_err if k in ho else trained_err).append(e)
    table = [["Shipped creature", "PCA, 24 numbers a part", "PCA, every sample kept", "Neural, its 256-number code"]]
    for k in probe[:6]:
        n = meta[k]["name"]
        table.append([n, f"{pca['ship'][n][24]:.1f}%" if pca and n in pca["ship"] else "–", f"{pca['full'][n]:.1f}%" if pca and n in pca["full"] else "–", f"{items.get(n, float('nan')):.1f}%"])
    table.append([f"Median, {len(trained_err) - 6} random trained lifeforms", "", "", f"{np.median(trained_err[6:] if len(trained_err) > 6 else trained_err):.1f}%"])
    table.append([f"Median, {len(held_err)} never trained on", "", "", f"{np.median(held_err):.1f}%" if held_err else "–"])
    # --- axes, map
    mu, V, A, ax = axes(Z, tr, meta)
    XY = tsne(Z)
    XY = (XY - XY.mean(0)) / XY.std(0)
    # --- newborns
    born, bz, sets = [], [], []

    def add(z, name, how, short):
        d = np.linalg.norm(Z - z, axis=1)
        k = int(np.argmin(d))
        born.append({"name": name, "how": how, "short": short, "near": meta[k]["name"], "dist": float(d[k] / np.median(np.linalg.norm(Z - Z.mean(0), axis=1)))})
        bz.append(np.asarray(z, np.float32))
        return len(born) - 1
    items_c, items_x = [], []
    for set_i, c, name, how, short, seed in _born_conditions(pr["cdim"]):
        (items_c if set_i == 0 else items_x).append(add(_draw(dec, net, P, c, seed), name, how, short))
    sets.append({"label": "One of each concept", "items": items_c})
    sets.append({"label": "Crosses between concepts", "items": items_x})
    arch, tried, spread = explore(dec, net, P, Z, tr, evals=int(os.environ.get("QD_EVALS", 1500)))
    best = sorted(arch.values(), key=lambda e: e["q"])[:24]
    items_e = [add(e["z"], f"Explorer {i + 1}", f"Found by the quality-diversity search ({e['how']}); elongation {e['f']['elong']:.2f}, skin {e['f']['skin']:.1f}.", e["how"].capitalize()) for i, e in enumerate(best)]
    sets.append({"label": "Explorers (quality-diversity search)", "items": items_e})
    # --- source meshes of the shipped creatures, in the normalized cube
    real = {}
    for k in probe[:6]:
        m = meta[k]
        if m["name"] not in R:
            continue
        v, t = R[m["name"]]["mesh"]
        vn = np.clip((np.asarray(v) - np.array(m["c"])) * m["s"], -1, 1)
        real[m["name"]] = {"v": base64.b64encode(np.round(vn * 32767).astype(np.int16).tobytes()).decode(),
                           "t": base64.b64encode(np.asarray(t, np.uint32 if len(vn) > 65535 else np.uint16).tobytes()).decode(), "t32": len(vn) > 65535}
    W = {}
    for k_, v_ in dec.state_dict().items():
        if k_ == "freq":
            continue
        W[k_] = _q8rows(v_.numpy()) if k_ == "fc.weight" else {"f16": _f16(v_.numpy())}
    from collections import Counter
    fams = []
    for m in meta:
        if m["family"] not in fams:
            fams.append(m["family"])
    log = st["log"]
    data = {
        "W": W, "zdim": ZDIM, "nf": 6, "ch": 16, "width": 160, "mlp_in": 16 + 3 + 36 + 64,
        "codes": _f16(Z), "families": fams, "concepts": CONCEPTS,
        "meta": [{"name": m["name"], "family": m["family"], "concept": m["concept"], "kind": m["kind"], "element": m["element"], "stage": m["stage"],
                  "in_game": bool(m["in_game"]), "shipped": bool(m.get("shipped")), "held": k in ho} for k, m in enumerate(meta)],
        "axes": ax, "axes_v": _f16(V), "axes_mean": _f16(mu), "axes_codes": _f16(A), "map_xy": _f16(XY),
        "born": born, "born_codes": _f16(np.stack(bz)), "born_sets": sets, "real": real,
        "err": {"items": items}, "table": table,
        "read": [[f, n] for f, n in Counter(m["family"] for m in meta).most_common()],
        "train": {"steps": st["step"], "minutes": round(sum(1 for _ in log) * 10), "loss": log[-1]["loss"] if log else None, "prior_steps": pr["steps"], "qd_tried": tried, "qd_cells": len(arch)},
    }
    data["text"] = _texts(data, len(meta), len(ho))
    with open(path, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", path, os.path.getsize(path) // 1024, "KB;", table, "explorers", len(arch), "of", tried)


def _texts(d, n, nh):
    t = d["train"]
    return {
        "lede": f"Every lifeform we have, {n} of them, each as a code of 256 numbers that one network has learned to draw. That covers the fauna kit in all four element forms, the shark, brittlestar and worm colony, the untested cell's fauna and alpine flora at every stage of growth, the mandelbulb flora, the reef and fungi labs, and the swarm cell's Tandava bodies in every pose. The body in the tank is drawn live by that network, on your graphics card. Any code is a body, so every blend, every step along an axis and every newborn from the prior is drawn the same way.",
        "map": f"All {n} lifeforms laid flat (t-SNE of their codes), or on any two learned axes. Click a point to draw it.",
        "born": f"New codes sampled from a diffusion model trained on every lifeform's code and its labels: ask it for a concept, or for half of one and half of another. The explorers come from a quality-diversity search that tried {t['qd_tried']} bodies and kept the most plausible one in each of {t['qd_cells']} cells of shape (how elongated, how much skin for its bulk), each in one piece and well away from every lifeform it learned from. None of these is judged by the celestial laws: they are skins, not specs.",
        "table": "Mean distance between the drawn skin and the body it was learned from, both ways, as a share of the body's length. The PCA columns are the last page's numbers for the same shipped creatures.",
        "tableNote": f"The decoder trained {t['steps']:,} steps on 4 CPU cores. The never-trained lifeforms were held out of training; their codes were fitted afterwards with the decoder frozen.",
        "limits": "The skin is learned, not the anatomy: a code has no bones, heart or prisms, so a newborn here is a form to look at and to hand to the fauna kit, not a creature the game can grow. Swarm bodies are the smooth envelope of their prisms. Thin parts thinner than one sample of the 128-cube are thickened to it. Every body is fitted to its own cube, so size is not in the code; the true size is kept beside it. The untested-cell fauna are the fauna kit's specs for those species; the cell's own configs were read for which species are in it.",
        "how": [
            "<b>A distance field for every lifeform.</b> Each body (a mesh, a prism plant, a voxel fungus, or a swarm's prisms) becomes a signed distance grid, 128 samples a side, in a cube fitted to it, keeping the eigen frame: travel or growth axis along the back, heart or holdfast at the origin.",
            f"<b>An auto-decoder.</b> Each lifeform owns a code of 256 numbers, learned together with one network (DeepSDF's recipe). The network turns a code into a 32-cube of features with three transposed 3D convolutions, then a small MLP reads the features at any point, with the point's Fourier features, and answers the distance to the skin there. It trained {t['steps']:,} steps, on points drawn mostly within a voxel or two of each skin.",
            f"<b>A diffusion prior.</b> A denoising diffusion model learned the codes themselves, conditioned on concept, element, growth stage and pose, with classifier-free guidance. It trained {t['prior_steps']:,} steps. Sampling it with one concept gives a new member; with two, a cross.",
            "<b>Drawn in the browser.</b> The code-to-features half runs in JavaScript; the per-point half runs as a WebGL2 shader over a 48, 64 or 96 cube, and the skin is drawn with surface nets.",
        ],
    }


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "grids"
    if cmd == "grids":
        grids()
    elif cmd == "train":
        train(float(sys.argv[2]) if len(sys.argv) > 2 else 1.0)
    elif cmd == "prior":
        prior(float(sys.argv[2]) if len(sys.argv) > 2 else 20.0)
    elif cmd == "montage":
        montage(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == "reborn":
        reborn(sys.argv[2])
    elif cmd == "export":
        export(sys.argv[2] if len(sys.argv) > 2 else os.path.join("/tmp", "neural_lifeforms.json"))
