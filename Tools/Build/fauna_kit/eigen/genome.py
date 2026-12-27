#!/usr/bin/env python3
"""MESH GENOMES: every lifeform as the same wire mesh, fitted vertex for vertex.

    python3 genome.py fit <name> [seed]      # fit one lifeform, print its errors, write /tmp/genome/<name>.<seed>.npz
    python3 genome.py fitall [seeds]         # every fauna lifeform (base form), in parallel
    python3 genome.py sheet <name> <png>     # shipped against fitted, drawn

Garrett, 2026-12-10: "sign distance fields are too limited and prone to making dust. we need something that has a mesh
output similar to our excellent examples: brittle star, worm colony, shark. we need a loss function that compares the
differences of vertex positions, face normals, etc. we need a genome that defines these things..."

THE GENOME is the game's own wire language (spindle.py): a body is STRANDS, each a three-sided tube or a two-wide ribbon
swept along a curve, the parts every shipped body is made of. One template holds NR ribbon strands and NT tube strands,
each a cubic B-spline of NC control points with a width and a roll at each control point, swept into RINGS rings.
Every lifform is the same template with its own numbers, so every vertex of one body has its partner on every other
body: a straight line between two genomes is a straight line for every vertex, and the mesh stays one mesh all the
way (no iso-surface, nothing to fall into dust). 2,880 vertices, under the Brittlestar's 5,072 bar.

THE LOSS compares meshes directly: vertex positions both ways (each template vertex to the body's surface, each
surface sample to the template's faces), face normals at matched points (two-sided: a ribbon has no inside), and
regularizers that keep rings evenly spaced and curves smooth.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.environ.get("GENOME_OUT", "/tmp/genome")
NR, NT = 16, 16            # ribbon strands, tube strands
NC, RINGS = 10, 36         # control points per strand, rings per strand
NS = NR + NT
SIDES = [2] * NR + [3] * NT
NVERT = RINGS * (2 * NR + 3 * NT)
TRUNK = NR                                  # the first tube is the trunk: it leaves the heart
PARENT = [NR + i for i in range(NR)] + [-1] + [TRUNK] * (NT - 1)   # ribbon i hangs on tube i (ribbon 0 on the trunk); tubes on the trunk
BRIDGE = RINGS // (NC - 3)                  # rings before a rooted strand's second control point: the wire that joins it on
NEG_W = float(os.environ.get("NEG_W", 3.0))   # weight of the negative-space term (faces must lie on the body)
FURN_W = float(os.environ.get("FURN_W", 3.0))   # weight of the furniture term (no skin inside a prism or the crystal)
FURN_TOL = 0.005          # depth (of the body's length) past which a point counts as inside
WMAX = 0.03               # widest a strand may be, of the body's length (the shipped wires are thin)


def bspline_matrix(n_ctrl=NC, n_out=RINGS, deg=3):
    """(n_out, n_ctrl): clamped uniform B-spline basis, so the curve starts and ends on its end control points."""
    k = deg
    knots = np.concatenate([np.zeros(k), np.linspace(0, 1, n_ctrl - k + 1), np.ones(k)])
    u = np.linspace(0, 1, n_out)
    u[-1] -= 1e-9

    def N(i, p, x):
        if p == 0:
            return ((knots[i] <= x) & (x < knots[i + 1])).astype(float)
        a = (x - knots[i]) / (knots[i + p] - knots[i]) if knots[i + p] > knots[i] else 0 * x
        b = (knots[i + p + 1] - x) / (knots[i + p + 1] - knots[i + 1]) if knots[i + p + 1] > knots[i + 1] else 0 * x
        return a * N(i, p - 1, x) + b * N(i + 1, p - 1, x)
    return np.stack([N(i, k, u) for i in range(n_ctrl)], 1)


def faces():
    """Triangles of the template (numpy, int32), and the strand each belongs to."""
    T, owner, base = [], [], 0
    for s, k in enumerate(SIDES):
        for j in range(RINGS - 1):
            for c in range(k if k > 2 else 1):
                a0, a1 = base + j * k + c, base + j * k + (c + 1) % k
                b0, b1 = base + (j + 1) * k + c, base + (j + 1) * k + (c + 1) % k
                T += [(a0, a1, b1), (a0, b1, b0)]
                owner += [s, s]
        base += RINGS * k
    return np.array(T, np.int32), np.array(owner, np.int32)


# ------------------------------------------------------------------ the decoder: genome -> mesh (torch, differentiable)

class Template:
    def __init__(self):
        import torch
        self.B = torch.tensor(bspline_matrix(), dtype=torch.float32)
        T, own = faces()
        self.T = torch.tensor(T, dtype=torch.long)
        self.own = own

    def mesh(self, ctrl, width, roll):
        """ctrl (NS, NC, 3), width (NS, NC), roll (NS, NC) -> vertices (NVERT, 3).
        The frame along each curve is parallel-transported (no flips), then turned by the roll."""
        import torch
        P = self.B @ ctrl                                   # (NS, RINGS, 3) centreline
        W = width @ self.B.T                                # (NS, RINGS)
        A = roll @ self.B.T
        d = torch.cat([P[:, 1:2] - P[:, 0:1], P[:, 2:] - P[:, :-2], P[:, -1:] - P[:, -2:-1]], 1)
        t = d / snorm(d)
        ref = torch.tensor([0.0, 1.0, 0.0]).expand_as(t[:, 0])
        alt = torch.tensor([1.0, 0.0, 0.0]).expand_as(t[:, 0])
        r0 = torch.where((t[:, 0] * ref).sum(-1, keepdim=True).abs() > 0.9, alt, ref)
        n = torch.cross(r0, t[:, 0], dim=-1)
        n = n / snorm(n)
        ns = [n]
        for j in range(1, RINGS):                          # rotation-minimizing frame: drop the new tangent's share
            n = n - (n * t[:, j]).sum(-1, keepdim=True) * t[:, j]
            n = n / snorm(n)
            ns.append(n)
        n1 = torch.stack(ns, 1)
        n2 = torch.cross(t, n1, dim=-1)
        out = []
        for s, k in enumerate(SIDES):
            ang = A[s][:, None] + torch.arange(k, dtype=torch.float32)[None] * (2 * math.pi / k)
            v = P[s][:, None] + W[s][:, None, None] * (torch.cos(ang)[..., None] * n1[s][:, None] + torch.sin(ang)[..., None] * n2[s][:, None])
            out.append(v.reshape(-1, 3))
        return torch.cat(out, 0)

    def face_geo(self, V):
        a, b, c = V[self.T[:, 0]], V[self.T[:, 1]], V[self.T[:, 2]]
        n = torch_cross(b - a, c - a)
        area = snorm(n)[:, 0]
        return (a + b + c) / 3, n / area[:, None], area


def snorm(x):
    """A norm whose gradient is finite at zero (a strand segment can shrink to nothing)."""
    return ((x ** 2).sum(-1, keepdim=True) + 1e-10).sqrt()


def torch_cross(a, b):
    import torch
    return torch.cross(a, b, dim=-1)


# ------------------------------------------------------------------ the bodies

def bodies(kinds=("fauna",), base_only=True):
    """{name: record} from the lifeform library (space.rows), the base form of each species by default."""
    import space as S
    out = {}
    for r in S.rows():
        if r["kind"] not in kinds:
            continue
        if base_only and r.get("element") not in (None, "Time") and not r.get("shipped"):
            continue
        if r["name"] == "Worm Colony":
            out.update(worm_members(r))                 # a colony is three kinds of member, never one body
            continue
        out[r["name"]] = r
    import curation as CU                           # the top of the bestiary and the shelved look-alikes (curation.py)
    for r in out.values():
        fam = CU.family_override(r.get("file") or "")
        if fam:
            r["family"] = fam
    return out


def worm_members(r):
    """The worm colony's three members (head, body segment, tail) as rows of their own, each in its own segment
    space with its furniture. Garrett, 2026-12-11: "the worm colony should not have been formed as one"."""
    import furniture as FU
    S = FU.specs()
    out = {}
    for role, (v, t, fu) in FU.worm_roles(S[r["file"]][1]).items():
        c0, L = normalize(v)
        out[FU.WORM_ROLE_NAME[role]] = {**{k: r[k] for k in ("species", "file", "kind", "family", "element", "stage", "in_game", "shipped")},
                                        "name": FU.WORM_ROLE_NAME[role], "role": role, "mesh": (v, t), "L": L, "furniture": fu}
    return out


def furniture(r):
    """A row's prisms and crystal (worm members carry theirs)."""
    if "furniture" in r:
        return r["furniture"]
    import furniture as FU
    return FU.furniture_of_row(r)


def surface_samples(v, t, n=6000, seed=0):
    """Area-weighted points on a mesh with their face normals."""
    v = np.asarray(v, float)
    t = np.asarray(t, int)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    cr = np.cross(b - a, c - a)
    ar = np.linalg.norm(cr, axis=1)
    ok = ar > 1e-12
    a, b, c, cr, ar = a[ok], b[ok], c[ok], cr[ok], ar[ok]
    rng = np.random.default_rng(seed)
    f = rng.choice(len(ar), n, p=ar / ar.sum())
    r1, r2 = rng.random(n), rng.random(n)
    s = np.sqrt(r1)
    p = (1 - s)[:, None] * a[f] + (s * (1 - r2))[:, None] * b[f] + (s * r2)[:, None] * c[f]
    return p, cr[f] / ar[f][:, None]


def normalize(v):
    """Centre and scale of a body: its bounding-box centre and longest side, so every body fits the same cube."""
    v = np.asarray(v, float)
    lo, hi = v.min(0), v.max(0)
    return (lo + hi) / 2, float((hi - lo).max())


def init_strands(P, seed):
    """Strands placed on the body before fitting: k-means clusters of its surface, each a straight segment along
    the cluster's long axis. Different seeds give different (equally lawful) starting assignments."""
    from scipy.cluster.vq import kmeans2
    rng = np.random.default_rng(seed)
    _, lab = kmeans2(P, NS, seed=int(rng.integers(1 << 30)), minit="++")
    ctrl = np.zeros((NS, NC, 3), np.float32)
    for s in range(NS):
        Q = P[lab == s]
        if len(Q) < 4:
            Q = P[rng.choice(len(P), 8)]
        mu = Q.mean(0)
        u, sv, vt = np.linalg.svd(Q - mu, full_matrices=False)
        ax = vt[0]
        proj = (Q - mu) @ ax
        lo, hi = np.percentile(proj, 3), np.percentile(proj, 97)
        ctrl[s] = mu + np.linspace(lo, hi, NC)[:, None] * ax
    return ctrl


# ------------------------------------------------------------------ rooted strands: every strand hangs on its parent

def along(P, u):
    """Points at fraction u (NS,) along centrelines P (NS, RINGS, 3): linear between rings (torch)."""
    import torch
    x = torch.nan_to_num(u, 0.5).clamp(0, 1) * (RINGS - 1)
    i0 = x.floor().clamp(0, RINGS - 2).long()
    f = (x - i0.float())[:, None]
    ar = torch.arange(P.shape[0])
    return P[ar, i0] * (1 - f) + P[ar, i0 + 1] * f


def absolute(trunk, u, off, B):
    """Relative genome -> absolute control points (NS, NC, 3). trunk (NC, 3); u (NS,) where each strand joins its
    parent (fraction along the parent); off (NS, NC-1, 3) the rest of its control points from that join. A strand's
    first control point is ON its parent, so no blend can set it loose (torch, differentiable)."""
    import torch
    ctrl = [None] * NS
    ctrl[TRUNK] = trunk
    Pt = B @ trunk
    tubes = [s for s in range(NS) if PARENT[s] == TRUNK]
    a = along(Pt[None].expand(len(tubes), -1, -1), u[tubes])
    for k, s in enumerate(tubes):
        ctrl[s] = torch.cat([a[k][None], a[k][None] + off[s]], 0)
    Ptube = torch.stack([B @ ctrl[NR + i] for i in range(NR)])        # the parents of the ribbons
    a = along(Ptube, u[:NR])
    for i in range(NR):
        ctrl[i] = torch.cat([a[i][None], a[i][None] + off[i]], 0)
    return torch.stack(ctrl)


def bridge_weight():
    """(NVERT,) weight of each template vertex in the vertex-to-surface terms: the joining wire of a rooted strand (its
    first BRIDGE rings) may cross open water, the rest must lie on the body."""
    w = []
    for s, k in enumerate(SIDES):
        for j in range(RINGS):
            w += [0.15 if (s != TRUNK and j < BRIDGE) else 1.0] * k
    return np.array(w, np.float32)


def init_rooted(P, seed):
    """Trunk along the body's long axis; 15 limb tubes and 16 ribbons on k-means clusters of the surface, each segment
    pointing away from its parent, ribbons given to the parent nearest them (Hungarian). Returns trunk, u, off."""
    from scipy.cluster.vq import kmeans2
    from scipy.optimize import linear_sum_assignment
    rng = np.random.default_rng(seed)
    mu = P.mean(0)
    _, _, vt = np.linalg.svd(P - mu, full_matrices=False)
    pr = (P - mu) @ vt[0]
    trunk = mu + np.linspace(np.percentile(pr, 2), np.percentile(pr, 98), NC)[:, None] * vt[0]
    if seed % 2:
        trunk = trunk[::-1].copy()                                      # the other direction: another lawful start

    def segs(n):
        _, lab = kmeans2(P, n, seed=int(rng.integers(1 << 30)), minit="++")
        out = []
        for c in range(n):
            Q = P[lab == c]
            if len(Q) < 4:
                Q = P[rng.choice(len(P), 8)]
            m = Q.mean(0)
            _, _, v = np.linalg.svd(Q - m, full_matrices=False)
            pj = (Q - m) @ v[0]
            out.append((m + np.percentile(pj, 3) * v[0], m + np.percentile(pj, 97) * v[0]))
        return out

    def nearest_on(line, p):
        d = np.linalg.norm(line - p, axis=1)
        i = int(np.argmin(d))
        return i / (len(line) - 1), line[i]
    tline = np.linspace(trunk[0], trunk[-1], 64)
    ctrl = np.zeros((NS, NC, 3), np.float32)
    u = np.zeros(NS, np.float32)
    ctrl[TRUNK] = trunk
    for s, (a, b) in zip([s for s in range(NS) if PARENT[s] == TRUNK], segs(NT - 1)):
        if np.linalg.norm(a - tline, axis=1).min() > np.linalg.norm(b - tline, axis=1).min():
            a, b = b, a
        u[s], root = nearest_on(tline, a)
        ctrl[s] = np.linspace(root, b, NC)
        ctrl[s, 1] = a                                                   # the joining wire runs root -> a
        ctrl[s, 2:] = np.linspace(a, b, NC - 2)
    rs = segs(NR)
    lines = [np.linspace(ctrl[NR + i][0], ctrl[NR + i][-1], 64) for i in range(NR)]
    cost = np.array([[min(np.linalg.norm(a - L_, axis=1).min(), np.linalg.norm(b - L_, axis=1).min()) for L_ in lines] for a, b in rs])
    ri, ci = linear_sum_assignment(cost)
    for r_, i in zip(ri, ci):
        a, b = rs[r_]
        L_ = lines[i]
        if np.linalg.norm(a - L_, axis=1).min() > np.linalg.norm(b - L_, axis=1).min():
            a, b = b, a
        u[i], root = nearest_on(L_, a)
        ctrl[i, 0] = root
        ctrl[i, 1] = a
        ctrl[i, 2:] = np.linspace(a, b, NC - 2)
    off = ctrl[:, 1:] - ctrl[:, :1]
    return ctrl[TRUNK], u, off


def nearest(A, B, tree=None):
    """For every point of A its nearest point of B: (distance, index), the distance with a gradient to both. The same
    numbers and gradients as `torch.cdist(A, B).min(1)` (only the nearest pair ever has one), found with a k-d tree, so a
    step does not measure every pair. `tree`: B's own, when B does not move."""
    import torch
    from scipy.spatial import cKDTree
    a = A.detach().numpy()
    if not np.isfinite(a).all() or (tree is None and not np.isfinite(B.detach().numpy()).all()):          # a start that degenerates: as before
        return torch.cdist(A, B).min(1)
    ix = torch.as_tensor((tree or cKDTree(B.detach().numpy())).query(a)[1], dtype=torch.long)
    return ((A - B[ix]) ** 2).sum(-1).clamp_min(1e-16).sqrt(), ix


def fit(v, t, seed=0, iters=700, n=3000, log=False, furn=None):
    """Fit the template to a mesh. Returns (genome dict, errors dict). `furn` (furniture.py) is the body's prisms and
    crystal: skin is kept out of them, as out of open water, and the body's own skin inside them is not a target."""
    import torch
    torch.manual_seed(seed)
    c0, L = normalize(v)
    vn = (np.asarray(v, float) - c0) / L
    P, Nt = surface_samples(vn, t, n, seed)
    Vs = vn[np.random.default_rng(seed).choice(len(vn), min(len(vn), 3000), replace=False)]
    FT = None
    if furn is not None:
        import furniture as FU
        FT = FU.torch_furniture(furn, c0, L)
        keep = FU.depth_np(P, FT) <= FURN_TOL                          # the body's own skin inside a prism or the crystal
        if keep.mean() > 0.5:                                          # is no target (unless the crystal swallows the body)
            P, Nt = P[keep], Nt[keep]
            Vs = Vs[FU.depth_np(Vs, FT) <= FURN_TOL]
        else:
            FT = None
    Pt, Ntt = torch.tensor(P, dtype=torch.float32), torch.tensor(Nt, dtype=torch.float32)
    Vt = torch.tensor(Vs, dtype=torch.float32)
    tm = Template()
    tr0, u0, off0 = init_rooted(P, seed)
    trunk = torch.tensor(tr0, requires_grad=True)
    ulog = torch.tensor(np.log(np.clip(u0, 0.02, 0.98) / (1 - np.clip(u0, 0.02, 0.98))), dtype=torch.float32, requires_grad=True)
    off = torch.tensor(off0, requires_grad=True)
    bw = torch.tensor(bridge_weight())
    fw = bw[tm.T].min(1).values                                         # a face on a joining wire may cross open water
    wraw = torch.full((NS, NC), -2.0, requires_grad=True)          # width = WMAX * sigmoid(wraw): starts ~0.005 of the body
    roll = torch.zeros((NS, NC), requires_grad=True)
    opt = torch.optim.Adam([{"params": [trunk, off], "lr": 4e-3}, {"params": [ulog], "lr": 1e-2}, {"params": [wraw, roll], "lr": 2e-2}])
    from scipy.spatial import cKDTree
    on_body = cKDTree(P.astype(np.float32))                             # the body does not move: one tree for the whole fit
    for it in range(iters):
        w = WMAX * torch.sigmoid(wraw)
        ctrl = absolute(trunk, torch.sigmoid(ulog), off, tm.B)
        V = tm.mesh(ctrl, w, roll)
        Fc, Fn, Fa = tm.face_geo(V)
        dv = nearest(V, Pt, on_body)[0] * bw                       # template vertex -> body surface
        e1 = dv.sum() / bw.sum() + 0.5 * dv.topk(NVERT // 20).values.mean()      # and the worst 5%: no stray spikes
        mn, ix = nearest(Pt, Fc)                                   # body surface -> template faces
        e2 = mn.mean()
        e3 = nearest(Vt, V)[0].mean()                                # body VERTICES -> template vertices
        nrm = 1 - (Fn[ix] * Ntt).sum(-1).abs().mean()              # face normals, two-sided
        df = nearest(Fc, Pt, on_body)[0] * fw                          # NEGATIVE SPACE: every face (not just its corners) on the body,
        e4 = (df * Fa).sum() / ((Fa * fw).sum() + 1e-9) + 0.5 * df.topk(len(df) // 20).values.mean()   # so a ribbon cannot span a hole
        P_ = tm.B @ ctrl
        seg = snorm(P_[:, 1:] - P_[:, :-1])[..., 0]
        even = ((seg - seg.mean(1, keepdim=True)) ** 2).mean() * 50
        smooth = ((ctrl[:, 2:] - 2 * ctrl[:, 1:-1] + ctrl[:, :-2]) ** 2).sum(-1).mean() * 2
        wn = 0.05 if it < iters // 2 else 0.3
        e5 = 0.0
        if FT is not None:                                             # FURNITURE: no skin inside a prism or the crystal
            import furniture as FU
            dz = FU.depth_torch(Fc, FT)
            e5 = (dz * Fa).sum() / (Fa.sum() + 1e-9) * 20 + FU.depth_torch(V, FT).mean() * 20
        loss = e1 + e2 + 0.5 * e3 + NEG_W * e4 + FURN_W * e5 + wn * nrm + even + smooth + 0.02 * (roll[:, 1:] - roll[:, :-1]).pow(2).mean()
        opt.zero_grad()
        if not torch.isfinite(loss):
            continue
        loss.backward()
        params = [trunk, off, ulog, wraw, roll]
        for p_ in params:                                              # a frame turning through a straight tangent can spike
            if p_.grad is not None:
                torch.nan_to_num_(p_.grad, 0.0, 0.0, 0.0)
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        if log and it % 150 == 0:
            print(it, f"v->s {e1.item():.4f} s->f {e2.item():.4f} vert {e3.item():.4f} normal {nrm.item():.3f}", flush=True)
    with torch.no_grad():
        w = WMAX * torch.sigmoid(wraw)
        ctrl = absolute(trunk, torch.sigmoid(ulog), off, tm.B)
        V = tm.mesh(ctrl, w, roll)
        Fc, Fn, Fa = tm.face_geo(V)
        mn, ix = torch.cdist(Pt, Fc).min(1)
        dvf = torch.cdist(V, Pt).min(1).values
        err = {"vert_to_surface": float((dvf * bw).sum() / bw.sum()) * 100,
               "surface_to_mesh": float(mn.mean()) * 100,
               "body_verts": float(torch.cdist(Vt, V).min(1).values.mean()) * 100,
               "normal_deg": float(torch.rad2deg(torch.arccos((Fn[ix] * Ntt).sum(-1).abs().clamp(0, 1))).mean()),
               "negative_space_pct": negative_space(Fc, Fa, fw, Pt)}
        if FT is not None:
            import furniture as FU
            a = Fa * (fw > 0.5)
            err["in_furniture_pct"] = float(100 * (a * (FU.depth_torch(Fc, FT) > FURN_TOL)).sum() / (a.sum() + 1e-12))
    g = {"ctrl": ctrl.detach().numpy(), "width": w.numpy(), "roll": roll.detach().numpy(), "centre": c0, "L": L,
         "trunk": trunk.detach().numpy(), "u": torch.sigmoid(ulog).detach().numpy(), "off": off.detach().numpy()}
    return g, err


def negative_space(Fc, Fa, fw, Pt, delta=0.01):
    """Share of the genome's skin (by area, joining wires left out) that lies more than delta (1% of the body) off the
    body's surface: skin where the body has none, a ribbon across a hole. The acceptance number for negative space."""
    import torch
    d = torch.cdist(Fc, Pt).min(1).values
    a = Fa * (fw > 0.5)
    return float(100 * (a * (d > delta)).sum() / (a.sum() + 1e-12))


_TEMPLATE = None


def decode(g):
    """Genome -> (vertices in the body's own space, triangles), numpy. The template is a constant: it is built once
    (building it was two thirds of a decode)."""
    global _TEMPLATE
    import torch
    if _TEMPLATE is None:
        _TEMPLATE = Template()
    tm = _TEMPLATE
    with torch.no_grad():
        V = tm.mesh(torch.as_tensor(g["ctrl"], dtype=torch.float32), torch.as_tensor(g["width"], dtype=torch.float32),
                    torch.as_tensor(g["roll"], dtype=torch.float32)).numpy()
    return V * g["L"] + np.asarray(g["centre"]), tm.T.numpy()


def save(name, seed, g, err):
    os.makedirs(OUT, exist_ok=True)
    safe = "".join(ch if ch.isalnum() else "_" for ch in name)
    np.savez(os.path.join(OUT, f"{safe}.{seed}.npz"), name=name, seed=seed, err=json.dumps(err), **{k: np.asarray(v) for k, v in g.items()})


def sheet(name, seed, png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    R = bodies(("fauna", "flora"), base_only=False)[name]
    safe = "".join(ch if ch.isalnum() else "_" for ch in name)
    z = np.load(os.path.join(OUT, f"{safe}.{seed}.npz"))
    V, T = decode({k: z[k] for k in ("ctrl", "width", "roll", "centre", "L")})
    v, t = (np.asarray(a) for a in R["mesh"])
    fig, axs = plt.subplots(2, 3, figsize=(15, 9), facecolor="#0b1424")
    for row, (vv, tt, col, lab) in enumerate([(v, t, "#ff8a7a", "shipped"), (V, T, "#5fe3ff", "genome")]):
        for c_, view in enumerate([(2, 1), (0, 1), (2, 0)]):
            A = axs[row][c_]
            A.set_facecolor("#0b1424")
            A.triplot(vv[:, view[0]], vv[:, view[1]], tt, lw=0.15, color=col)
            A.set_aspect("equal"); A.axis("off"); A.set_title(f"{name} {lab}", color="w", fontsize=9)
    fig.savefig(png, dpi=70)
    print(png)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "fit":
        name, seed = sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0
        R = bodies(("fauna", "flora"), base_only=False)[name]
        v, t = R["mesh"]
        g, err = fit(v, t, seed, iters=int(os.environ.get("ITERS", 900)), log=True)
        save(name, seed, g, err)
        print(name, {k: round(x, 3) for k, x in err.items()})
    elif cmd == "sheet":
        sheet(sys.argv[2], int(sys.argv[3]), sys.argv[4])


def _fit_job(args):
    name, seed = args
    os.environ["OMP_NUM_THREADS"] = "1"
    import torch
    torch.set_num_threads(1)
    safe = "".join(ch if ch.isalnum() else "_" for ch in name)
    if os.path.exists(os.path.join(OUT, f"{safe}.{seed}.npz")):
        return name, seed, None
    v, t = _BODIES[name]["mesh"]
    for attempt in range(3):
        try:
            g, err = fit(v, t, seed + 100 * attempt, iters=int(os.environ.get("ITERS", 700)), n=int(os.environ.get("NPTS", 3000)),
                         furn=furniture(_BODIES[name]))
            if all(np.isfinite(g[k]).all() for k in ("ctrl", "width", "roll")):
                break
        except Exception as e:                                          # a start that degenerates: start elsewhere
            print(name, seed, "attempt", attempt, "failed:", e, flush=True)
    else:
        print(name, seed, "no finite fit in 3 starts", flush=True)
        return name, seed, None
    save(name, seed, g, err)
    print(name, seed, {k: round(x, 2) for k, x in err.items()}, flush=True)
    return name, seed, err


_BODIES = {}


def fitall(extra_seeds=("Shark", "Brittlestar", "Worm Colony Segment")):
    """Every fauna species' base form (shipped element forms are the same mesh, so once), seed 0; the three
    examples also with seeds 1 and 2, the degenerate alternatives the search chooses between."""
    from multiprocessing import Pool
    B = bodies(("fauna",))
    names = [n for n, r in B.items() if not (r.get("shipped") and r.get("element") not in (None, "Time"))]
    _BODIES.update(B)
    jobs = [(n, s) for n in extra_seeds for s in (0, 1, 2)] + [(n, 0) for n in names if n not in extra_seeds]
    print(len(jobs), "fits", flush=True)
    with Pool(os.cpu_count() or 4) as pool:
        for _ in pool.imap_unordered(_fit_job, jobs):
            pass


if __name__ == "__main__" and sys.argv[1] == "fitall":
    fitall()
