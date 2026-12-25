"""Shapes for a cell's parts, as triangle soups: float arrays (n, 3, 3), every face wound so that
cross(b - a, c - a) points OUT of the solid (Unity's front face). Everything is a closed, prism-cut solid, because the
materials the parts wear draw front faces only and shade by facing (/world-look rules 1 and 4)."""
from __future__ import annotations

import math

import numpy as np

import world as W


def join(*soups):
    return np.concatenate([np.asarray(s, float).reshape(-1, 3, 3) for s in soups if len(s)])


def place(soup, R=None, at=(0, 0, 0), scale=1.0):
    s = np.asarray(soup, float) * np.asarray(scale, float)
    return (s @ np.asarray(R).T if R is not None else s) + np.asarray(at, float)


def fan(loop):
    """A convex polygon as triangles, seen from the side its corners run counter-clockwise."""
    p = np.asarray(loop, float)
    return np.array([[p[0], p[i], p[i + 1]] for i in range(1, len(p) - 1)])


def skin(rings, closed=False, caps=True):
    """Join equal loops of corners (each counter-clockwise when looked at from the far end) into one solid."""
    r = [np.asarray(x, float) for x in rings]
    out = []
    pairs = list(zip(r, r[1:])) + ([(r[-1], r[0])] if closed else [])
    for a, b in pairs:
        a2, b2 = np.roll(a, -1, 0), np.roll(b, -1, 0)
        out += [np.stack([a, a2, b2], 1), np.stack([a, b2, b], 1)]
    if caps and not closed:
        out += [fan(r[0][::-1]), fan(r[-1])]
    s = np.concatenate(out)
    area = np.linalg.norm(np.cross(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0]), axis=1)
    return s[area > 1e-9]


def loop(sides, a, b=None, turn=0.0):
    """Corners of a regular polygon in the xy plane, counter-clockwise seen from +z; half-axes a and b."""
    t = turn + np.arange(sides) * 2 * math.pi / sides
    return np.column_stack([a * np.cos(t), (a if b is None else b) * np.sin(t), np.zeros(sides)])


def tube(points, width, height=None, up=None, sides=4, closed=False, taper=None, turn=0.0):
    """A bar along a curve. `up` is the way its height looks: a vector, a function of the point, or None (carried along
    without twisting). `taper(t)` scales the section."""
    p = np.asarray(points, float)
    n = len(p)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0)
    t = W.unit(t)
    h = width if height is None else height
    base = loop(sides, width / 2, h / 2, turn)
    y = None
    rings = []
    for i in range(n):
        want = up(p[i]) if callable(up) else up
        if want is None:
            want = W.tangent_pair(t[i])[1] if y is None else y
        y = W.unit(np.asarray(want, float) - t[i] * (np.asarray(want, float) @ t[i]))
        x = np.cross(y, t[i])
        f = taper(i / max(1, n - 1)) if taper else 1.0
        rings.append(p[i] + f * (base[:, :1] * x + base[:, 1:2] * y))
    return skin(rings, closed)


def strut(a, b, width, height=None, up=None, sides=4, pinch=1.0):
    """A straight bar from a to b; pinch < 1 narrows its two ends, which gives the cut-gem bar the fleet's rings use."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if pinch == 1.0:
        return tube([a, b], width, height, up, sides)
    return tube([a, a + (b - a) * 0.25, a + (b - a) * 0.75, b], width, height, up, sides,
                taper=lambda t: pinch if t in (0, 1) else 1.0)


def spike(base, tip, radius, sides=5, shoulder=None, turn=0.0):
    """A pointed crystal: a straight shaft to `shoulder` (a share of its length), then the point. None: a plain cone."""
    base, tip = np.asarray(base, float), np.asarray(tip, float)
    F = W.frame(tip - base)
    ring = loop(sides, radius, turn=turn) @ F.T
    out = [fan((base + ring)[::-1])]
    last = base + ring
    if shoulder:
        nxt = base + (tip - base) * shoulder + ring * 0.92
        out.append(skin([last, nxt], caps=False))
        last = nxt
    out.append(np.stack([last, np.roll(last, -1, 0), np.broadcast_to(tip, last.shape)], 1))
    return np.concatenate(out)


def slab(outline, thick, bevel=0.0):
    """A flat piece in the xz plane (outline (n, 2) of x, z, any winding, star-shaped about its mean), `thick` in y,
    its two faces drawn in by `bevel` so its rim is cut like a gem's."""
    q = np.asarray(outline, float)
    c = q.mean(0)
    area = 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
    if area > 0:                       # x, z counter-clockwise is clockwise seen from +y
        q = q[::-1]
    inner = c + (q - c) * (1 - bevel)
    lift = lambda v, y: np.column_stack([v[:, 0], np.full(len(v), y), v[:, 1]])
    rings = [lift(inner, -thick / 2)] + ([lift(q, 0)] if bevel else []) + [lift(inner, thick / 2)]
    s = skin(rings, caps=False)
    mid = [np.array([c[0], y, c[1]]) for y in (-thick / 2, thick / 2)]
    lo, hi = rings[0], rings[-1]
    s = np.concatenate([s, np.stack([np.roll(lo, -1, 0), lo, np.broadcast_to(mid[0], lo.shape)], 1),
                        np.stack([hi, np.roll(hi, -1, 0), np.broadcast_to(mid[1], hi.shape)], 1)])
    return s


def sheet(f, us, vs, thick):
    """A curved panel: f(u, v) sampled on a grid, `thick` deep (a number or a function of u, v), closed all round. Its front looks along cross(dv, du)."""
    g = np.array([[f(u, v) for v in vs] for u in us], float)
    du, dv = np.gradient(g, axis=0), np.gradient(g, axis=1)
    n = W.unit(np.cross(dv, du))
    t = np.array([[thick(u, v) if callable(thick) else thick for v in vs] for u in us])[..., None] / 2
    A, B = g + n * t, g - n * t

    def grid(a):
        p, q, r, s = a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]
        return np.concatenate([np.stack([p, q, r], 2).reshape(-1, 3, 3), np.stack([p, r, s], 2).reshape(-1, 3, 3)])
    out = [grid(A), grid(B)[:, ::-1]]
    rim = [(A[0], B[0], 1), (A[-1], B[-1], 0), (A[:, 0], B[:, 0], 0), (A[:, -1], B[:, -1], 1)]
    for a, b, flip in rim:
        s = np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)])
        out.append(s[:, ::-1] if flip else s)
    s = np.concatenate(out)
    area = np.linalg.norm(np.cross(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0]), axis=1)
    return s[area > 1e-9]


# ── the sphere ───────────────────────────────────────────────────────────────────────────────

_ICO = {}


def icosphere(level):
    """(unit vertices, triangles) - the same order CapsuleMembrane generates: a level's points are a prefix of the next's."""
    if level in _ICO:
        return _ICO[level]
    if level == 0:
        b = 2 / (1 + math.sqrt(5))
        v = np.array([(0, b, -1), (b, 1, 0), (-b, 1, 0), (0, b, 1), (0, -b, 1), (-1, 0, b), (0, -b, -1), (1, 0, -b),
                      (1, 0, b), (-1, 0, -b), (b, -1, 0), (-b, -1, 0)], float)
        t = np.array([2, 1, 0, 1, 2, 3, 5, 2, 3, 3, 8, 1, 3, 4, 8, 3, 5, 4, 0, 1, 7, 7, 1, 8, 6, 7, 8, 6, 8, 10,
                      8, 4, 10, 4, 11, 10, 4, 5, 11, 11, 5, 9, 9, 5, 2, 9, 2, 0, 6, 0, 7, 9, 0, 6, 11, 9, 6, 10, 11, 6]).reshape(-1, 3)
        back = np.einsum("ij,ij->i", np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), v[t[:, 0]]) < 0
        t[back] = t[back][:, ::-1]                             # the game's list winds one face the other way
        _ICO[0] = W.unit(v), t
        return _ICO[0]
    v, t = icosphere(level - 1)
    v, mid, out = list(v), {}, []

    def m(a, b):
        k = (min(a, b), max(a, b))
        if k not in mid:
            mid[k] = len(v)
            v.append(W.unit((v[a] + v[b]) / 2))
        return mid[k]
    for a, b, c in t:
        ab, bc, ca = m(a, b), m(b, c), m(c, a)
        out += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
    _ICO[level] = np.array(v), np.array(out)
    return _ICO[level]


def outward(soup):
    """Turn each face of a shell round the origin to look away from it."""
    s = np.array(soup, float)
    n = np.cross(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0])
    flip = (n * s.mean(1)).sum(1) < 0
    s[flip] = s[flip][:, ::-1]
    return s


def hull(points):
    """Triangles of the convex hull of points on a sphere: their Delaunay mesh, outward. Incremental, no scipy."""
    P = np.asarray(points, float)
    order = np.arange(len(P))
    i0, i1 = 0, int(np.argmax(np.linalg.norm(P - P[0], axis=1)))
    d = np.linalg.norm(np.cross(P - P[i0], P[i1] - P[i0]), axis=1)
    i2 = int(np.argmax(d))
    n = np.cross(P[i1] - P[i0], P[i2] - P[i0])
    i3 = int(np.argmax(np.abs((P - P[i0]) @ n)))
    c = P[[i0, i1, i2, i3]].mean(0)
    faces = []
    for f in ((i0, i1, i2), (i0, i1, i3), (i0, i2, i3), (i1, i2, i3)):
        a, b, e = P[list(f)]
        faces.append(f if np.cross(b - a, e - a) @ (a - c) > 0 else f[::-1])
    F = np.array(faces)
    N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    O = (N * P[F[:, 0]]).sum(1)
    for i in order:
        if i in (i0, i1, i2, i3):
            continue
        seen = N @ P[i] > O + 1e-12
        if not seen.any():
            continue
        f = F[seen]
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
        have = {(a, b) for a, b in e.tolist()}
        rim = np.array([(a, b) for a, b in e.tolist() if (b, a) not in have])
        new = np.column_stack([rim, np.full(len(rim), i)])
        nn = np.cross(P[new[:, 1]] - P[new[:, 0]], P[new[:, 2]] - P[new[:, 0]])
        F = np.concatenate([F[~seen], new])
        N = np.concatenate([N[~seen], nn])
        O = np.concatenate([O[~seen], (nn * P[new[:, 0]]).sum(1)])
    return F


def dual(tris, points):
    """The Voronoi net of a Delaunay mesh on the unit sphere: (corner directions, [(corner, corner, site, site)])."""
    P = np.asarray(points, float)
    a, b, c = P[tris[:, 0]], P[tris[:, 1]], P[tris[:, 2]]
    corners = W.unit(np.cross(b - a, c - a))
    side = {}
    edges = []
    for k, t in enumerate(np.asarray(tris).tolist()):
        for u, v in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            j = side.pop((v, u), None)
            if j is None:
                side[(u, v)] = k
            else:
                edges.append((j, k, v, u))
    return corners, edges


def neighbours(tris, n):
    out = [set() for _ in range(n)]
    for a, b, c in np.asarray(tris).tolist():
        out[a] |= {b, c}
        out[b] |= {a, c}
        out[c] |= {a, b}
    return [sorted(s) for s in out]


def relaxed(n, seed, rounds=12, jitter=0.35, even=1.0):
    """n points over the sphere with no lattice to see: a jittered even spread, pushed apart `rounds` times."""
    rng = np.random.default_rng(seed)
    p = W.unit(W.fibonacci(n) + rng.normal(size=(n, 3)) * jitter * math.sqrt(4 * math.pi / n))
    want = even * 0.95 * math.sqrt(4 * math.pi / n)
    for _ in range(rounds):
        d = p[:, None] - p[None]
        r = np.linalg.norm(d, axis=2) + np.eye(n) * 9
        push = np.where(r < want, (want - r) / r, 0)
        p = W.unit(p + 0.35 * (d * push[..., None]).sum(1))
    return p


def fingerprint(level, waves, seed, steps=260, drive=0.35, bias=0.0):
    """A labyrinth over the sphere: Swift-Hohenberg stripes, about `waves` of them pole to pole, on the icosphere's points.
    The pattern sand, skin and brain coral settle into: even spacing, forks, and no direction preferred. One value a point."""
    v, t = icosphere(level)
    nb = neighbours(t, len(v))
    w = max(map(len, nb))
    idx = np.array([x + [i] * (w - len(x)) for i, x in enumerate(nb)])
    deg = np.array([len(x) for x in nb], float)
    h2 = 1.5 * ((v[idx[:, 0]] - v) ** 2).sum(1).mean()          # the six-neighbour Laplacian's 2 / (3 h^2)
    lap = lambda x: (x[idx].sum(1) - x * w) * (6 / deg) / h2
    k2 = (2.0 * waves) ** 2                                     # wavenumber: `waves` crests from pole to pole
    u = np.random.default_rng(seed).normal(size=len(v)) * 0.2
    dt = 0.8 / (1 + 8 / (h2 * k2)) ** 2 * 2
    for _ in range(steps):
        a = u + lap(u) / k2
        u = u + dt * (drive * u + bias * u * u - u ** 3 - (a + lap(a) / k2))
    return v, t, u / np.abs(u).max()


def contour(v, t, u, level=0.0):
    """The curves u = level over a mesh, each a list of points; u is higher on their left seen from outside."""
    nxt, start = {}, {}
    for tri in np.asarray(t).tolist():
        cut = []
        for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            if (u[a] > level) != (u[b] > level):
                cut.append(((min(a, b), max(a, b)), u[a] > level))
        if len(cut) == 2:
            (e0, down0), (e1, _d) = cut
            a, b = (e0, e1) if down0 else (e1, e0)
            nxt[a] = b
            start[b] = a

    def at(e):
        a, b = e
        s = (level - u[a]) / (u[b] - u[a])
        return W.unit(v[a] * (1 - s) + v[b] * s)
    out, left = [], set(nxt)
    while left:
        e = min(left)
        run = []
        while e in left:
            left.discard(e)
            run.append(at(e))
            e = nxt[e]
        run.append(at(e))
        out.append(np.array(run))
    return out


def nets(field, lo, hi, step):
    """The surface field = 0 (solid where field < 0) as quads cut in two: naive surface nets. field takes (..., 3)."""
    n = int(math.ceil((hi - lo) / step)) + 1
    ax = lo + np.arange(n) * step
    G = np.stack(np.meshgrid(ax, ax, ax, indexing="ij"), -1)
    f = field(G)
    s = f < 0
    corner = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cut = lambda a, i, j, k: a[i:n - 1 + i, j:n - 1 + j, k:n - 1 + k]
    count = sum(cut(s, *c).astype(int) for c in corner)
    live = (count > 0) & (count < 8)
    acc, num = np.zeros((n - 1,) * 3 + (3,)), np.zeros((n - 1,) * 3)
    for a in corner:
        for b in corner:
            if sum(y - x for x, y in zip(a, b)) != 1 or any(y < x for x, y in zip(a, b)):
                continue
            fa, fb = cut(f, *a), cut(f, *b)
            x = (fa < 0) != (fb < 0)
            q = np.where(x, fa / np.where(x, fa - fb, 1), 0)[..., None]
            acc += np.where(x[..., None], cut(G, *a) * (1 - q) + cut(G, *b) * q, 0)
            num += x
    P = acc / np.maximum(num, 1)[..., None]
    out = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        i = np.argwhere(np.take(s, range(n - 1), axis) != np.take(s, range(1, n), axis))
        i = i[(i[:, u] > 0) & (i[:, v] > 0) & (i[:, u] < n - 1) & (i[:, v] < n - 1)]
        e = np.eye(3, dtype=int)
        quad = [P[tuple((i - du * e[u] - dv * e[v]).T)] for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0))]
        inside = s[tuple(i.T)]                              # solid at the near end: the face looks along +axis
        q = np.stack(quad, 1)
        q[~inside] = q[~inside][:, ::-1]
        out += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    del live
    out = np.concatenate(out)
    area = np.linalg.norm(np.cross(out[:, 1] - out[:, 0], out[:, 2] - out[:, 0]), axis=1)
    return out[area > 1e-9]


def thicken(soup, normals, depth):
    """An open sheet (wound to face along `normals`, one a corner) made a solid `depth` deep, its cut edges closed."""
    s, n = np.asarray(soup, float), np.asarray(normals, float)
    flip = (np.cross(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0]) * n.mean(1)).sum(1) < 0
    s, n = s.copy(), n.copy()
    s[flip], n[flip] = s[flip][:, ::-1], n[flip][:, ::-1]
    A, B = s + n * depth / 2, s - n * depth / 2
    key = lambda p: tuple(np.round(p, 5))
    side = {}
    for i in range(len(s)):
        for j in range(3):
            a, b = key(s[i, j]), key(s[i, (j + 1) % 3])
            if (b, a) in side:
                del side[(b, a)]
            else:
                side[(a, b)] = (i, j)
    out = [A, B[:, ::-1]]
    for i, j in side.values():
        q = (j + 1) % 3
        out.append(np.array([[A[i, j], B[i, j], B[i, q]], [A[i, j], B[i, q], A[i, q]]]))
    s = np.concatenate(out)
    area = np.linalg.norm(np.cross(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0]), axis=1)
    return s[area > 1e-9]


def volume(soup):
    """Signed volume: positive when every face looks out."""
    return float(np.einsum("ij,ij->i", soup[:, 0], np.cross(soup[:, 1], soup[:, 2])).sum() / 6)


def smooth(soup, rounds=2, pull=0.5):
    """Ease the kinks out of a solid that came off a grid (Taubin: in, then back out, so it keeps its size)."""
    s = np.asarray(soup, float)
    v, t = np.unique(np.round(s.reshape(-1, 3), 6), axis=0, return_inverse=True)
    t = t.reshape(-1, 3)
    e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1), axis=0)
    n = np.bincount(e.ravel(), minlength=len(v))[:, None]
    for _ in range(rounds):
        for step in (pull, -pull * 1.04):
            to = np.zeros_like(v)
            np.add.at(to, e[:, 0], v[e[:, 1]])
            np.add.at(to, e[:, 1], v[e[:, 0]])
            v = v + step * (to / n - v)
    return v[t]
