#!/usr/bin/env python3
"""Surfaces for the eigenfauna: the body as it is drawn, not only its bones.

    python3 Tools/Build/fauna_kit/eigen/surface.py fit       # fields for every creature, eigen-trunks, eigen-limbs, errors
    python3 Tools/Build/fauna_kit/eigen/surface.py show NAME K # a PNG of NAME rebuilt from K numbers per part, beside its mesh
    python3 Tools/Build/fauna_kit/eigen/surface.py export [json] # what the page draws, newborns into born/ (needs scipy)

Skeleton first still: the plan vector (eigenfauna.py) places the trunk and every ring's copies. Each PART then carries a
detail field laid along its own bone, so a fin, an arm segment or the shark's lattice means the same thing wherever the
plan puts it:

  trunk  a box round the travel axis, front to back of the trunk's own mesh (72 x 36 x 36 samples);
  limb   a box that follows the limb's centreline: along its length, and two ways across it in a frame that turns with
         the limb (40 x 20 x 20). The copies of a ring share one field (a mirrored pair's second copy is read mirrored).

A field holds the distance to the part's real mesh, in samples, cut off at 3; the surface is where it crosses 0.6
(a naive surface net). PCA over every creature's trunk field gives the eigen-trunks, over every ring of every creature
the eigen-limbs. The box sizes are body-plan numbers and ride in the plan vector.

Meshes come from the kit itself (body.from_spec): a shipped creature's skin as the game draws it, a grown one's spindles
(spindle.mesh) and membranes. Nothing here changes a spec or a prefab.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import eigenfauna as EF  # noqa: E402

GT = (72, 36, 36)      # trunk samples: along z (front to back), x, y
GL = (40, 20, 20)      # limb samples: along the bone, across (a), across (b)
S0, S1 = -0.12, 1.12   # a limb box runs a little past both ends of its bone
CLAMP, ISO = 3.0, 0.6
M = 40                 # points on a limb's smoothed centreline
PAD = 2.5              # samples of room round a part's mesh


# ---------------------------------------------------------------- meshes

def wire_geometry(w):
    import spindle as SP
    if w.get("source") == "grown" or w.get("membrane"):
        v, t = SP.mesh(w)
    else:
        v, t = w["verts"], w["tris"]
    v = np.asarray(v, float).reshape(-1, 3)
    t = np.asarray(t, int).reshape(-1, 3)
    return v, t


def creature_mesh(spec, shipped):
    """[(name, limb, verts, tris)] in the frame the plan reads the creature in (a shipped body turned as orient() does)."""
    import body as BODY
    made = BODY.from_spec(spec)
    turn = None
    if shipped:
        ax = EF.orient_axis([[list(map(float, q)) for q in L["at"]] for L in spec.get("limbs", [])])
        turn = EF.AXES[ax]
    out = []
    for w in made["wires"]:
        v, t = wire_geometry(w)
        if not len(v) or not len(t):
            continue
        if turn:
            v = np.array([turn(list(q)) for q in v], float)
        out.append((w.get("name"), w.get("limb"), v, t))
    return out


def sample_tris(v, t, h, cap=160000, seed=0):
    """Points on a triangle soup, about h apart (and every vertex)."""
    rng = np.random.default_rng(seed)
    A, B, Cc = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    area = 0.5 * np.linalg.norm(np.cross(B - A, Cc - A), axis=1)
    n = np.ceil(area / (h * h) * 2.0).astype(int)
    tot = n.sum()
    if tot > cap:
        n = np.ceil(n * cap / tot).astype(int)
    idx = np.repeat(np.arange(len(t)), n)
    r1, r2 = rng.random(len(idx)), rng.random(len(idx))
    flip = r1 + r2 > 1
    r1[flip], r2[flip] = 1 - r1[flip], 1 - r2[flip]
    P = A[idx] + r1[:, None] * (B - A)[idx] + r2[:, None] * (Cc - A)[idx]
    mids = np.concatenate([(A + B) / 2, (B + Cc) / 2, (Cc + A) / 2])
    return np.concatenate([P, v, mids])


# ---------------------------------------------------------------- parts

def parts(spec, shipped):
    """The plan (eigenfauna.rings_of) and every part's mesh: trunk triangles, and per kept ring per copy."""
    plan = EF.rings_of(spec, shipped)
    if plan is None:
        return None
    L = plan["L"]
    rings = plan["rings"][:EF.SLOTS]
    where = {a["name"]: ("trunk", 0) for a in plan["axial"]}
    for s, ring in enumerate(rings):
        for k, c in enumerate(ring["copies"]):
            where[c["name"]] = (s, k)
    polys = [(nm, R * L) for nm, R in ((a["name"], a["R"]) for a in plan["axial"])]
    polys += [(c["name"], c["R"] * L) for ring in rings for c in ring["copies"]]
    trunk, limb = [], {}
    dropped = 0
    for name, lname, v, t in creature_mesh(spec, shipped):
        key = where.get(lname) if not shipped else None
        if key is None:
            c = v.mean(0)
            if math.hypot(c[0], c[1]) < 0.2 * L and (shipped or not lname or lname not in where):
                key = ("trunk", 0) if shipped else None
            if key is None:                      # the limb whose bone most of the mesh lies nearest
                best, bd = None, 1e18
                sub = v[:: max(1, len(v) // 400)]
                for nm, P in polys:
                    d = np.mean(np.min(np.linalg.norm(sub[:, None, :] - P[None, :, :], axis=2), axis=1))
                    if d < bd:
                        best, bd = nm, d
                key = where.get(best)
        if key is None:
            dropped += 1
            continue
        if key[0] == "trunk":
            trunk.append((v, t))
        else:
            limb.setdefault(key, []).append((v, t))
    return {"plan": plan, "L": L, "rings": rings, "trunk": trunk, "limb": limb, "dropped": dropped}


def soup(pieces):
    if not pieces:
        return np.zeros((0, 3)), np.zeros((0, 3), int)
    vs, ts, o = [], [], 0
    for v, t in pieces:
        vs.append(v)
        ts.append(t + o)
        o += len(v)
    return np.concatenate(vs), np.concatenate(ts)


# ---------------------------------------------------------------- frames

def centreline(P):
    """A limb's bone, M points evenly along it, smoothed; arc share s; frames T, N, B. Same arithmetic as the page."""
    P = np.asarray(P, float)
    Q = EF.resample(P, M)
    for _ in range(2):
        Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
    seg = np.linalg.norm(np.diff(Q, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    s = s / max(s[-1], 1e-9)
    T = np.zeros_like(Q)
    T[1:-1] = Q[2:] - Q[:-2]
    T[0], T[-1] = Q[1] - Q[0], Q[-1] - Q[-2]
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    d = Q[-1] - Q[0]
    d = d / max(np.linalg.norm(d), 1e-9)
    if abs(d[2]) < 0.85:
        ref = np.array([0.0, 0.0, 1.0])
    else:
        m = Q[M // 2]
        r = math.hypot(m[0], m[1])
        ref = np.array([m[0] / r, m[1] / r, 0.0]) if r > 1e-6 else np.array([1.0, 0.0, 0.0])
    N = ref[None, :] - (T @ ref)[:, None] * T
    bad = np.linalg.norm(N, axis=1) < 1e-4
    if bad.any():
        alt = np.array([1.0, 0.0, 0.0]) if abs(ref[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        N[bad] = alt - (T[bad] @ alt)[:, None] * T[bad]
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    B = np.cross(T, N)
    return Q, s, T, N, B


def to_local(p, frame, sign=1.0):
    """World points -> (s, a, b) on a limb's bone."""
    Q, s, T, N, B = frame
    A, D = Q[:-1], Q[1:] - Q[:-1]
    dd = np.maximum((D * D).sum(1), 1e-12)
    t = ((p[:, None, :] - A[None]) * D[None]).sum(2) / dd[None]
    lo = np.zeros(len(A)); lo[0] = -np.inf
    hi = np.ones(len(A)); hi[-1] = np.inf
    t = np.clip(t, lo[None], hi[None])
    foot = A[None] + t[:, :, None] * D[None]
    dist = np.linalg.norm(p[:, None, :] - foot, axis=2)
    i = np.argmin(dist, 1)
    ti = t[np.arange(len(p)), i]
    tc = np.clip(ti, 0, 1)[:, None]
    sp = s[i] + ti * (s[i + 1] - s[i])
    Nf = N[i] * (1 - tc) + N[i + 1] * tc
    Bf = B[i] * (1 - tc) + B[i + 1] * tc
    Nf /= np.linalg.norm(Nf, axis=1, keepdims=True)
    Bf /= np.linalg.norm(Bf, axis=1, keepdims=True)
    d = p - foot[np.arange(len(p)), i]
    return np.stack([sp, (d * Nf).sum(1), sign * (d * Bf).sum(1)], 1)


def from_local(q, frame, sign=1.0):
    """(s, a, b) -> world, the page's way: the point at share s on the bone (straight on past the ends) plus a, b."""
    Q, s, T, N, B = frame
    sp = q[:, 0]
    i = np.clip(np.searchsorted(s, sp, side="right") - 1, 0, M - 2)
    f = (sp - s[i]) / np.maximum(s[i + 1] - s[i], 1e-9)
    fc = np.clip(f, 0, 1)[:, None]
    P = Q[i] + f[:, None] * (Q[i + 1] - Q[i])
    Nf = N[i] * (1 - fc) + N[i + 1] * fc
    Bf = B[i] * (1 - fc) + B[i + 1] * fc
    Nf /= np.linalg.norm(Nf, axis=1, keepdims=True)
    Bf /= np.linalg.norm(Bf, axis=1, keepdims=True)
    return P + q[:, 1:2] * Nf + sign * q[:, 2:3] * Bf


# ---------------------------------------------------------------- fields

def splat(idx, shape):
    """Distance (in samples) from every sample to the nearest point, cut off at CLAMP."""
    F = np.full(int(np.prod(shape)), CLAMP, float)
    if not len(idx):
        return F.reshape(shape)
    base = np.round(idx).astype(int)
    r = int(math.ceil(CLAMP))
    offs = np.array([(i, j, k) for i in range(-r, r + 1) for j in range(-r, r + 1) for k in range(-r, r + 1) if i * i + j * j + k * k <= (r + 0.5) ** 2])
    sh = np.array(shape)
    for o in offs:
        g = base + o
        ok = np.all((g >= 0) & (g < sh), 1)
        if not ok.any():
            continue
        g = g[ok]
        d = np.linalg.norm(g - idx[ok], axis=1)
        np.minimum.at(F, np.ravel_multi_index(g.T, shape), d)
    return np.minimum(F, CLAMP).reshape(shape)


def trunk_box(v, L):
    """(zf, zb, rx, ry) in shares of L: the trunk mesh's reach front and back, and across, with PAD samples of room."""
    if not len(v):
        return np.array([0.0, -0.3, 0.03, 0.03])
    zf, zb = v[:, 2].max(), v[:, 2].min()
    rx, ry = max(np.abs(v[:, 0]).max(), 0.02 * L), max(np.abs(v[:, 1]).max(), 0.02 * L)
    dz = (zf - zb) * PAD / (GT[0] - 1 - 2 * PAD)
    rx *= (GT[1] - 1) / (GT[1] - 1 - 2 * PAD)
    ry *= (GT[2] - 1) / (GT[2] - 1 - 2 * PAD)
    return np.array([zf + dz, zb - dz, rx, ry]) / L


def trunk_index(p, box, L):
    zf, zb, rx, ry = box * L
    return np.stack([(zf - p[:, 2]) / (zf - zb) * (GT[0] - 1), (p[:, 0] + rx) / (2 * rx) * (GT[1] - 1),
                     (p[:, 1] + ry) / (2 * ry) * (GT[2] - 1)], 1)


def trunk_world(idx, box, L):
    zf, zb, rx, ry = box * L
    return np.stack([-rx + 2 * rx * idx[:, 1] / (GT[1] - 1), -ry + 2 * ry * idx[:, 2] / (GT[2] - 1),
                     zf - (zf - zb) * idx[:, 0] / (GT[0] - 1)], 1)


def limb_box(locs, L):
    """(ra, rb) in shares of L: how far the limb's mesh reaches across its bone, with PAD samples of room."""
    if not len(locs):
        return np.array([0.01, 0.01])
    ra = max(np.abs(locs[:, 1]).max(), 0.004 * L) * (GL[1] - 1) / (GL[1] - 1 - 2 * PAD)
    rb = max(np.abs(locs[:, 2]).max(), 0.004 * L) * (GL[2] - 1) / (GL[2] - 1 - 2 * PAD)
    return np.array([ra, rb]) / L


def limb_index(q, box, L):
    ra, rb = box * L
    return np.stack([(q[:, 0] - S0) / (S1 - S0) * (GL[0] - 1), (q[:, 1] + ra) / (2 * ra) * (GL[1] - 1),
                     (q[:, 2] + rb) / (2 * rb) * (GL[2] - 1)], 1)


def limb_local(idx, box, L):
    ra, rb = box * L
    return np.stack([S0 + (S1 - S0) * idx[:, 0] / (GL[0] - 1), -ra + 2 * ra * idx[:, 1] / (GL[1] - 1),
                     -rb + 2 * rb * idx[:, 2] / (GL[2] - 1)], 1)


def fields(spec, shipped):
    """Everything one creature contributes: plan, trunk box + field, and per kept ring its box + field (copies averaged)."""
    P = parts(spec, shipped)
    return None if P is None else fields_from_parts(P)


def fields_from_parts(P):
    """fields() for parts already read: {"L", "rings" (plan rings, copies with R), "trunk": [(v, t)], "limb": {(s, k): [(v, t)]}}."""
    L = P["L"]
    tv, tt = soup(P["trunk"])
    tbox = trunk_box(tv, L)
    if len(tv):
        vox = min((tbox[0] - tbox[1]) / (GT[0] - 1), 2 * tbox[2] / (GT[1] - 1), 2 * tbox[3] / (GT[2] - 1)) * L
        pts = sample_tris(tv, tt, 0.45 * vox)
        TF = splat(trunk_index(pts, tbox, L), GT)
    else:
        TF = np.full(GT, CLAMP)
    rings = []
    for s, ring in enumerate(P["rings"]):
        n, mir = len(ring["copies"]), ring["mirror"]
        locs = []
        frames = []
        for k, c in enumerate(ring["copies"]):
            fr = centreline(c["R"] * L)
            sign = -1.0 if (mir and k == 1) else 1.0
            frames.append((fr, sign))
            pieces = P["limb"].get((s, k), [])
            v, t = soup(pieces)
            locs.append((v, t, to_local(v, fr, sign) if len(v) else np.zeros((0, 3))))
        allq = np.concatenate([q for _, _, q in locs]) if any(len(q) for _, _, q in locs) else np.zeros((0, 3))
        box = limb_box(allq, L)
        if not len(allq):
            rings.append({"box": box, "field": np.full(GL, CLAMP), "bare": True})
            continue
        acc = []
        for (v, t, _), (fr, sign) in zip(locs, frames):
            if not len(v):
                continue
            span = np.linalg.norm(np.diff(fr[0], axis=0), axis=1).sum()
            vox = min(span * (S1 - S0) / (GL[0] - 1), 2 * box[0] * L / (GL[1] - 1), 2 * box[1] * L / (GL[2] - 1))
            pts = sample_tris(v, t, 0.45 * vox, cap=90000)
            acc.append(splat(limb_index(to_local(pts, fr, sign), box, L), GL))
        rings.append({"box": box, "field": np.mean(acc, 0), "bare": False})
    allv = soup([(v, t) for v, t in P["trunk"]] + [x for pcs in P["limb"].values() for x in pcs])
    return {"plan": P.get("plan"), "L": L, "tbox": tbox, "tfield": TF, "rings": rings, "mesh": allv, "dropped": P.get("dropped", 0)}


# ---------------------------------------------------------------- surface nets

_CORNERS = np.array([(i, j, k) for k in (0, 1) for j in (0, 1) for i in (0, 1)])
_EDGES = [(a, b) for a in range(8) for b in range(a + 1, 8) if np.abs(_CORNERS[a] - _CORNERS[b]).sum() == 1]


def surface_net(F, iso=ISO):
    """(verts in sample coordinates, quads as triangle pairs) where F crosses iso. Naive surface nets."""
    nx, ny, nz = F.shape
    ins = F < iso
    c = np.stack([F[i:nx - 1 + i, j:ny - 1 + j, k:nz - 1 + k] for i, j, k in _CORNERS], -1)   # (nx-1, ny-1, nz-1, 8)
    cin = c < iso
    mixed = cin.any(-1) & ~cin.all(-1)
    cells = np.argwhere(mixed)
    if not len(cells):
        return np.zeros((0, 3)), np.zeros((0, 3), int)
    cv = c[mixed]
    acc = np.zeros((len(cells), 3))
    cnt = np.zeros(len(cells))
    for a, b in _EDGES:
        fa, fb = cv[:, a], cv[:, b]
        cross = (fa < iso) != (fb < iso)
        t = np.where(cross, (iso - fa) / np.where(cross, fb - fa, 1), 0)
        p = _CORNERS[a] + t[:, None] * (_CORNERS[b] - _CORNERS[a])
        acc += np.where(cross[:, None], p, 0)
        cnt += cross
    verts = cells + acc / cnt[:, None]
    vid = -np.ones((nx - 1, ny - 1, nz - 1), int)
    vid[tuple(cells.T)] = np.arange(len(cells))
    tris = []
    for ax in range(3):
        # an edge along ax from sample g to g+e crosses: the four cells round it make a quad
        e = np.zeros(3, int); e[ax] = 1
        u, w = [a for a in range(3) if a != ax]
        sl0 = [slice(0, n - 1) if a == ax else slice(1, n - 1) for a, n in enumerate(F.shape)]
        sl1 = [slice(1, n) if a == ax else slice(1, n - 1) for a, n in enumerate(F.shape)]
        a0, a1 = ins[tuple(sl0)], ins[tuple(sl1)]
        g = np.argwhere(a0 != a1)
        if not len(g):
            continue
        g = g + np.array([0 if a == ax else 1 for a in range(3)])
        flip = a0[tuple((g - np.array([0 if a == ax else 1 for a in range(3)])).T)]
        def cell(du, dw):
            h = g.copy(); h[:, u] -= du; h[:, w] -= dw
            return vid[tuple(h.T)]
        q = np.stack([cell(1, 1), cell(0, 1), cell(0, 0), cell(1, 0)], 1)
        okq = (q >= 0).all(1)
        q, flip = q[okq], flip[okq]
        q[flip] = q[flip][:, ::-1]
        tris.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))
    return verts, (np.concatenate(tris) if tris else np.zeros((0, 3), int))


# ---------------------------------------------------------------- the whole body

def iso_for(F, occ):
    """The level at which a share `occ` of the samples lies inside: a decoded or blended field keeps its part's bulk
    (a field read back exactly gives ISO again). None: the fixed level."""
    if occ is None or occ <= 0:
        return ISO
    return float(np.clip(np.quantile(F, min(occ, 0.5)), 0.15, 2.0))


def rebuild(plan_x, tbox, tfield, rings, tocc=None):
    """A plan vector, the trunk's box + field and per slot (box, field[, occupancy]) or None -> world triangles."""
    L = math.exp(plan_x[0])
    out = []
    v, t = surface_net(tfield, iso_for(tfield, tocc))
    if len(v):
        out.append((trunk_world(v, np.asarray(tbox), L), t))
    for s in range(EF.SLOTS):
        d = EF._slot(plan_x, s)
        if d["present"] < 0.5 or d["count"] < 1.2 or rings[s] is None:
            continue
        n = int(round(d["count"]))
        mir = d["mirror"] > 0.5 and n == 2
        box, F = rings[s][:2]
        v, t = surface_net(F, iso_for(F, rings[s][2] if len(rings[s]) > 2 else None))
        if not len(v):
            continue
        q = limb_local(v, np.asarray(box), L)
        for k, R in enumerate(EF.place(d["canon"], n, mir, EF.theta0_of(d, n))):
            fr = centreline(R * L)
            out.append((from_local(q, fr, -1.0 if (mir and k == 1) else 1.0), t))
    return out


def chamfer(a, b):
    """Mean nearest distance a->b and b->a (and the 90th percentile of both)."""
    from scipy.spatial import cKDTree
    if not len(a) or not len(b):
        return float("inf"), float("inf")
    da, _ = cKDTree(b).query(a)
    db, _ = cKDTree(a).query(b)
    both = np.concatenate([da, db])
    return 0.5 * (da.mean() + db.mean()), float(np.percentile(both, 90))


def surface_points(pieces, h):
    pts = [sample_tris(v, t, h, cap=40000) for v, t in pieces if len(v) and len(t)]
    return np.concatenate(pts) if pts else np.zeros((0, 3))


# ---------------------------------------------------------------- the corpus and its eigen-parts

SHIPPED_WEIGHT = 8.0   # a shipped creature counts as eight grown ones: the eigenfauna must span the fauna in the game


class PCA:
    """PCA with a weight per sample (a weighted mean, and the SVD of the rows scaled by the root of their weights)."""
    def __init__(self, X, w=None):
        w = np.ones(len(X)) if w is None else np.asarray(w, float)
        self.mean = (w[:, None] * X).sum(0) / w.sum()
        U, S, Vt = np.linalg.svd(np.sqrt(w)[:, None] * (X - self.mean), full_matrices=False)
        self.modes, self.sd = Vt, S / math.sqrt(max(1.0, w.sum() - 1))
        self.var = self.sd ** 2 / max((self.sd ** 2).sum(), 1e-12)

    def code(self, x, k=None):
        w = self.modes @ (x - self.mean)
        return w if k is None else w[:k]

    def decode(self, w):
        w = np.asarray(w, float)
        return self.mean + w @ self.modes[: len(w)]


PLAN_EXTRA = ["t.zf", "t.zb", "t.rx", "t.ry"] + [f"s{s}.{k}" for s in range(EF.SLOTS) for k in ("ra", "rb")]


def _one(item):
    os.environ["OMP_NUM_THREADS"] = "1"
    name, shipped, spec = item
    x, notes = EF.encode(spec, shipped)
    if x is None:
        return None
    f = fields(spec, shipped)
    extra = list(f["tbox"])
    for s in range(EF.SLOTS):
        extra += list(f["rings"][s]["box"]) if s < len(f["rings"]) else [0.0, 0.0]
    return {"name": spec.get("species", name), "file": name, "shipped": shipped, "x": x,
            "extra": np.array(extra), "tfield": f["tfield"].astype(np.float32),
            "rings": [(r["box"], r["field"].astype(np.float32), r["bare"]) for r in f["rings"]],
            "L": f["L"], "mesh": f["mesh"], "dropped": f["dropped"]}


def corpus(cache=os.path.join("/tmp", "eigenfauna_fields.pkl")):
    """Every creature's plan (with its part boxes), trunk field and ring fields. Cached: the fields take minutes."""
    import pickle
    from multiprocessing import Pool
    if os.path.exists(cache):
        with open(cache, "rb") as f:
            rows = pickle.load(f)
        specs = {name: (shipped, spec) for name, shipped, spec in EF.load_specs()}
        for r in rows:                     # the plan vector is cheap: always read it fresh
            r["spec"] = specs[r["file"]][1]
            r["x"] = EF.encode(r["spec"], r["shipped"])[0]
        return rows
    specs = EF.load_specs()
    with Pool(max(1, (os.cpu_count() or 2) - 0)) as pool:
        got = pool.map(_one, specs, chunksize=1)
    rows = []
    for (name, shipped, spec), r in zip(specs, got):
        if r is not None:
            r["spec"] = spec
            rows.append(r)
    with open(cache, "wb") as f:
        pickle.dump([{k: v for k, v in r.items() if k != "spec"} for r in rows], f)
    return rows


def model(rows):
    """Plan PCA (the plan vector plus the part boxes), eigen-trunks, eigen-limbs."""
    W = np.concatenate([EF.WEIGHT, np.full(len(PLAN_EXTRA), 2.0)])
    X = np.array([np.concatenate([r["x"], r["extra"]]) for r in rows])
    sw = np.array([SHIPPED_WEIGHT if r["shipped"] else 1.0 for r in rows])
    plan = PCA(X / (1.0 / W), sw)
    plan.scale = 1.0 / W
    trunk = PCA(np.array([r["tfield"].ravel() for r in rows], float), sw)
    limbs = [(i, s) for i, r in enumerate(rows) for s, (b, F, bare) in enumerate(r["rings"]) if not bare]
    limb = PCA(np.array([rows[i]["rings"][s][1].ravel() for i, s in limbs], float), [sw[i] for i, s in limbs])
    return plan, trunk, limb, limbs


def plan_parts(y):
    """A decoded plan row -> (plan vector, trunk box, ring boxes)."""
    x = y[: EF.DIM]
    e = y[EF.DIM:]
    return x, e[:4], [e[4 + 2 * s: 6 + 2 * s] for s in range(EF.SLOTS)]


def rebuild_k(rows, i, plan, trunk, limb, k, kt=None, kl=None):
    kt = k if kt is None else kt
    kl = k if kl is None else kl
    r = rows[i]
    y = np.concatenate([r["x"], r["extra"]])
    yk = plan.mean * plan.scale + plan.scale * (plan.code(y / plan.scale, k) @ plan.modes[:k]) if k else plan.mean * plan.scale
    x, tbox, rboxes = plan_parts(yk)
    TF = trunk.decode(trunk.code(r["tfield"].ravel(), kt)).reshape(GT)
    rings = []
    for s in range(EF.SLOTS):
        if s < len(r["rings"]) and not r["rings"][s][2]:
            F = limb.decode(limb.code(r["rings"][s][1].ravel(), kl)).reshape(GL)
            rings.append((rboxes[s], F, occ(r["rings"][s][1])))
        else:
            rings.append(None)
    return rebuild(x, tbox, TF, rings, occ(r["tfield"]))


def occ(F):
    return float(np.mean(np.asarray(F) < ISO))


def report():
    rows = corpus()
    plan, trunk, limb, limbs = model(rows)
    print(f"{len(rows)} creatures; {len(limbs)} limb fields; trunk field {np.prod(GT)} samples, limb field {np.prod(GL)}")
    print("eigen-trunks, variance of the first 10:", " ".join(f"{100 * v:.1f}" for v in trunk.var[:10]))
    print("eigen-limbs,  variance of the first 10:", " ".join(f"{100 * v:.1f}" for v in limb.var[:10]))
    want = [i for i, r in enumerate(rows) if r["shipped"]] + [i for i, r in enumerate(rows) if not r["shipped"]][::10]
    for i in want:
        r = rows[i]
        real = surface_points([(r["mesh"][0], r["mesh"][1])], 0.004 * r["L"])
        line = []
        for k in (4, 8, 12, 20, 40, 80):
            pieces = rebuild_k(rows, i, plan, trunk, limb, k)
            got = np.concatenate([v for v, t in pieces]) if pieces else np.zeros((0, 3))
            m, p90 = chamfer(real, got)
            line.append(f"K{k} {100 * m / r['L']:.1f}%")
        print(f"  {r['name']:12s}", "  ".join(line))


def show(name, k):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = corpus()
    plan, trunk, limb, limbs = model(rows)
    i = next(j for j, r in enumerate(rows) if r["name"].lower() == name.lower() or r["file"] == name)
    pieces = rebuild_k(rows, i, plan, trunk, limb, k)
    r = rows[i]
    fig, ax = plt.subplots(2, 3, figsize=(18, 10))
    for row, (pcs, col) in enumerate([([r["mesh"]], "#567"), (pieces, "#0a8")]):
        for v, t in pcs:
            for a, (p, q) in zip(ax[row], [(2, 1), (0, 2), (0, 1)]):
                if len(t):
                    a.triplot(v[:, p], v[:, q], t, lw=0.15, color=col)
    for a in ax.ravel():
        a.set_aspect("equal")
    out = f"/tmp/ef/{r['file']}_k{k}.png"
    fig.savefig(out, dpi=60)
    print(out)


# ---------------------------------------------------------------- export: what the page draws

KS = list(range(0, 25))     # the page's slider: K numbers for the plan, K for the trunk, K for each ring's limb


def q8(a):
    """A float array as (int8 list, scale)."""
    a = np.asarray(a, float)
    s = float(np.abs(a).max()) / 127 or 1.0
    return np.round(a / s).astype(np.int8), s


def b64(a):
    import base64
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def codes_of(rows, plan, trunk, limb, i, kf=24):
    r = rows[i]
    y = np.concatenate([r["x"], r["extra"]])
    return {"plan": [round(float(c), 5) for c in plan.code(y / plan.scale)],
            "trunk": [round(float(c), 4) for c in trunk.code(r["tfield"].ravel().astype(float), kf)],
            "limbs": [None if (s >= len(r["rings"]) or r["rings"][s][2]) else [round(float(c), 4) for c in limb.code(r["rings"][s][1].ravel().astype(float), kf)]
                      for s in range(EF.SLOTS)],
            "tocc": round(occ(r["tfield"]), 5),
            "locc": [None if (s >= len(r["rings"]) or r["rings"][s][2]) else round(occ(r["rings"][s][1]), 5) for s in range(EF.SLOTS)]}


def stick_error(r):
    """The first eigenfauna page drew every limb as a tapered tube on its bone: how far that is from the real mesh."""
    real = surface_points([r["mesh"]], 0.004 * r["L"])
    plan = EF.rings_of(r["spec"], r["shipped"])
    pts = []
    for R, g in [(a["R"] * r["L"], a["g"] or [0.7, 0.25]) for a in plan["axial"]] + [(c["R"] * r["L"], c["g"] or [0.7, 0.25]) for ring in plan["rings"] for c in ring["copies"]]:
        Q, s, T, N, B = centreline(R)
        for j in range(M):
            rad = g[0] + (g[1] - g[0]) * s[j]
            for a in np.linspace(0, 2 * math.pi, 12, endpoint=False):
                pts.append(Q[j] + rad * (math.cos(a) * N[j] + math.sin(a) * B[j]))
    return 100 * chamfer(real, np.array(pts))[0] / r["L"]


def _err_job(args):
    i, k = args
    r = _G["rows"][i]
    pcs = rebuild_k(_G["rows"], i, _G["plan"], _G["trunk"], _G["limb"], k)
    got = np.concatenate([v for v, t in pcs]) if pcs else np.zeros((0, 3))
    real = surface_points([r["mesh"]], 0.004 * r["L"])
    m = chamfer(real, got)[0]
    return i, k, (100 * m / r["L"]) if math.isfinite(m) else None


_G = {}


def breed(rows, plan, trunk, limb, n=24, seed=7, kf=24):
    """Newborns: two parents' eigen codes blended and nudged (plan, trunk and every ring's limb), the plan decoded to a
    spec and judged by the kit's laws, its outline kept only if it stands apart from every grown body and newborn."""
    import random
    rng = random.Random(seed)
    others = [(r["name"], EF.views_of(r["name"], r["spec"])) for r in rows if not r["shipped"]]
    born, tries, why_not = [], 0, {}
    cs = [codes_of(rows, plan, trunk, limb, i, kf) for i in range(len(rows))]
    shipped = [i for i, r in enumerate(rows) if r["shipped"]]
    while len(born) < n and tries < n * 25:
        tries += 1
        a = rng.choice(shipped) if rng.random() < 0.4 else rng.randrange(len(rows))
        kin = np.argsort([np.linalg.norm(np.subtract(cs[a]["plan"][:12], c["plan"][:12]) / plan.sd[:12]) for c in cs])[1:9]
        b = int(rng.choice(list(kin)))      # parents from one family: a blend of two strangers is two ghosts
        if a == b:
            continue
        t = rng.uniform(0.3, 0.7)
        mix = lambda u, v: [(1 - t) * p + t * q for p, q in zip(u, v)]
        pc = mix(cs[a]["plan"], cs[b]["plan"])
        for k in range(8):
            pc[k] += rng.gauss(0, 0.35) * plan.sd[k]
        y = plan.scale * plan.decode(pc)
        x, tbox, rboxes = plan_parts(y)
        spec, why = EF.decode_spec(x, f"Eigen{len(born) + 1:02d}")
        if why:
            why_not[why] = why_not.get(why, 0) + 1
            continue
        errs, verts, near, d, v = EF.judge(spec, others)
        if errs:
            key = errs[0].split(" ")[0]
            why_not[key] = why_not.get(key, 0) + 1
            continue
        others.append((spec["species"], v))
        tc = mix(cs[a]["trunk"], cs[b]["trunk"])
        lc, lo = [], []
        for s in range(EF.SLOTS):
            la, lb = cs[a]["limbs"][s], cs[b]["limbs"][s]
            oa, ob = cs[a]["locc"][s], cs[b]["locc"][s]
            lc.append(mix(la, lb) if la and lb else (la or lb or (cs[a]["limbs"][0] or cs[b]["limbs"][0])))
            lo.append((1 - t) * oa + t * ob if la and lb else (oa or ob or cs[a]["locc"][0] or cs[b]["locc"][0]))
        # the bones the page draws are the lawful spec's: each ring's copies, by the slot they were decoded from
        slots_used = [d_["slot"] for d_ in (EF._slot(x, s) for s in range(EF.SLOTS)) if d_["present"] > 0.5 and d_["count"] > 1.2]
        bones = []
        for ri, s in enumerate(slots_used):
            paths = [sp["path"] for sp in spec["spindles"] if sp["name"].startswith(f"R{ri}Arm") or sp["name"].startswith(f"R{ri}Barb")]
            bones.append({"slot": s, "copies": [[[round(c, 2) for c in q] for q in p] for p in paths]})
        born.append({"name": spec["species"], "parents": [rows[a]["name"], rows[b]["name"]], "t": round(t, 2),
                     "plan": [round(float(c), 5) for c in pc], "trunk": [round(float(c), 4) for c in tc],
                     "limbs": [[round(float(c), 4) for c in l] if l else None for l in lc],
                     "tocc": round((1 - t) * cs[a]["tocc"] + t * cs[b]["tocc"], 5), "locc": [round(o, 5) if o else None for o in lo],
                     "tbox": [round(float(c), 5) for c in tbox], "boxes": [[round(float(c), 5) for c in bx] for bx in rboxes],
                     "L": round(math.exp(x[0]), 3), "bones": bones, "sym": spec["symmetry"], "verts": verts, "near": near,
                     "dist": round(d, 3), "spec": spec})
    return born, tries, why_not


def export(path, kf=24):
    import json
    import pprint
    from multiprocessing import Pool
    rows = corpus()
    plan, trunk, limb, limbs = model(rows)
    _G.update(rows=rows, plan=plan, trunk=trunk, limb=limb)
    ship = [i for i, r in enumerate(rows) if r["shipped"]]
    jobs = [(i, k) for i in ship for k in KS] + [(i, k) for i in range(len(rows)) for k in (4, 8, 12, 16, 20, 24)]
    with Pool(os.cpu_count() or 2) as pool:
        res = pool.map(_err_job, jobs, chunksize=2)
    err = {}
    for i, k, e in res:
        err.setdefault(i, {})[k] = e
    median = {k: round(float(np.median([err[i][k] for i in range(len(rows)) if err[i].get(k) is not None])), 2) for k in (4, 8, 12, 16, 20, 24)}
    full = {}
    for i in ship:                      # every number kept: the fields themselves, not their eigen codes
        r = rows[i]
        y = np.concatenate([r["x"], r["extra"]])
        x, tbox, rboxes = plan_parts(y)
        pcs = rebuild(x, tbox, r["tfield"], [(rboxes[s], r["rings"][s][1]) if s < len(r["rings"]) and not r["rings"][s][2] else None for s in range(EF.SLOTS)])
        full[i] = round(100 * chamfer(surface_points([r["mesh"]], 0.004 * r["L"]), np.concatenate([v for v, t in pcs]))[0] / r["L"], 2)
    born, tries, why_not = breed(rows, plan, trunk, limb)
    tm, ts = q8(trunk.modes[:kf])
    lm, ls = q8(limb.modes[:kf])
    real = {}
    for i in ship:
        v, t = rows[i]["mesh"]
        real[rows[i]["name"]] = {"v": b64(np.round(v * 100).astype(np.int16)), "t": b64(t.astype(np.uint16)), "n": len(v)}
    data = {
        "keys": EF.KEYS + PLAN_EXTRA, "slot_keys": EF.SLOT_KEYS, "slots": EF.SLOTS, "pts": EF.PTS, "dim": EF.DIM,
        "plan": {"mean": plan.mean.round(6).tolist(), "scale": plan.scale.round(6).tolist(), "modes": plan.modes.round(6).tolist(),
                 "sd": plan.sd.round(6).tolist(), "var": plan.var.round(5).tolist()},
        "grid": {"GT": GT, "GL": GL, "S0": S0, "S1": S1, "M": M, "iso": ISO, "clamp": CLAMP},
        "trunk": {"mean": b64(np.round(trunk.mean / CLAMP * 255).clip(0, 255).astype(np.uint8)), "modes": b64(tm), "scale": ts,
                  "sd": trunk.sd[:kf].round(4).tolist(), "var": trunk.var[:kf].round(5).tolist()},
        "limb": {"mean": b64(np.round(limb.mean / CLAMP * 255).clip(0, 255).astype(np.uint8)), "modes": b64(lm), "scale": ls,
                 "sd": limb.sd[:kf].round(4).tolist(), "var": limb.var[:kf].round(5).tolist()},
        "corpus": [{"name": r["name"], "shipped": r["shipped"], "L": round(r["L"], 3), **codes_of(rows, plan, trunk, limb, i, kf)} for i, r in enumerate(rows)],
        "real": real,
        "err": {"ks": KS, "ship": {rows[i]["name"]: [err[i][k] for k in KS] for i in ship}, "median": median,
                "full": {rows[i]["name"]: full[i] for i in ship}, "stick": {rows[i]["name"]: round(stick_error(rows[i]), 2) for i in ship},
                "shipped_weight": SHIPPED_WEIGHT},
        "born": [{k: v for k, v in b.items() if k != "spec"} for b in born], "born_tries": tries, "why_not": why_not,
    }
    with open(path, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    born_dir = os.path.join(HERE, "born")
    os.makedirs(born_dir, exist_ok=True)
    for old in os.listdir(born_dir):
        if old.endswith(".py"):
            os.remove(os.path.join(born_dir, old))
    for b in born:
        spec = b["spec"]
        with open(os.path.join(born_dir, spec["species"].lower() + ".py"), "w") as f:
            f.write(f'"""{spec["species"]}: bred from the eigenfauna (eigen/surface.py export), not drawn by hand.\n\n'
                    f'Parents: {b["parents"][0]} and {b["parents"][1]}, blended {b["t"]}, nudged. Outline {b["dist"]} from the {b["near"]}; '
                    f'{b["verts"]} vertices. It passes celestial.check. Its surface (the eigen fields) is drawn on the page; the game\n'
                    f'builds this spec as grown spindles until a mesh is baked from the fields. Whether it is a creature is a person\'s to judge.\n"""\n')
            f.write("SPEC = " + pprint.pformat(spec, width=120, sort_dicts=False) + "\n")
    print("wrote", path, os.path.getsize(path) // 1024, "KB;", len(born), "newborns from", tries, "draws; turned away", why_not)
    print("shipped error by K:", {rows[i]["name"]: [err[i][k] for k in (4, 8, 12, 16, 24)] for i in ship}, "full", full, "median", median)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fit"
    if cmd == "fit":
        report()
    elif cmd == "show":
        show(sys.argv[2], int(sys.argv[3]))
    elif cmd == "export":
        export(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "eigenfauna.json"))
