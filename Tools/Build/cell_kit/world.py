"""The WORLD builder: a cell environment written as Python, held flush, and baked for the game.

A world is a list of prisms (centre, rotation, size, domain, kind) plus the planting sites it prepares for flora.
`World` gives the few shapes nearly every cell is made of (a rod along a curve, a ring, a plate, a patch of plates on a
surface) and three duties the game asks of any world (Docs/ECOSYSTEM.md 13.1, 18.1, 62):

  * nothing inside the nucleus or outside the membrane (`keep`, applied as prisms are added);
  * no prism inside another (`settle`: a later prism yields, first by shrinking, then by leaving);
  * the same bytes on every machine (randomness only through `w.rng`, one seeded generator).

Conventions: a prism's local z is its long axis, y its face normal, x its width. Sizes are FULL extents in world units.
"""
from __future__ import annotations

import math
import struct

import numpy as np

JADE, RUBY, BLUE, GOLD = 1, 2, 3, 4            # Domains.cs (Blue is the neutral)
TEAMS = (JADE, RUBY, GOLD)
PLAIN, DANGER, SHIELDED, SUPER = 0, 1, 2, 3    # PrismKind.cs
BED, CLIMB, BASKET, WATER, LEDGE = 1, 2, 4, 8, 16   # FloraSiteKind

GOLDEN = 2.39996323
SHIELD_REACH = 3.0                             # OctahedronMeshGenerator.CIRCUMSCRIBING_SCALE


def unit(v):
    v = np.asarray(v, float)
    if v.shape == (3,):                                    # one vector, the usual case: the same sum without numpy's overhead
        a, b, c = v.tolist()
        n = math.sqrt(a * a + b * b + c * c)
        return v / (1 if n < 1e-12 else n)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n < 1e-12, 1, n)


def cross(a, b):
    """np.cross for two single vectors: the same numbers in a fraction of the time."""
    (a, b, c), (x, y, z) = a.tolist(), b.tolist()
    return np.array([b * z - c * y, c * x - a * z, a * y - b * x])


def frame(z, y=None):
    """Rotation matrix (columns x, y, z) with local z along `z` and local y as near `y` as it can be."""
    z = unit(z)
    y = np.array([0.0, 1, 0]) if y is None else unit(y)
    if abs(np.dot(z, y)) > 0.999:
        y = np.array([1.0, 0, 0]) if abs(z[0]) < 0.9 else np.array([0, 0, 1.0])
    x = unit(cross(y, z))
    return np.array([x, cross(z, x), z]).T.copy()


def tangent_pair(n):
    """Two unit vectors spanning the plane across `n`."""
    f = frame(n)
    return f[:, 0], f[:, 1]


def fibonacci(n):
    """n points spread evenly over the unit sphere: the arrangement with no up."""
    k = np.arange(n) + 0.5
    y = 1 - 2 * k / n
    s = np.sqrt(np.maximum(0, 1 - y * y))
    a = GOLDEN * k
    return np.column_stack([np.cos(a) * s, y, np.sin(a) * s])


def resample(points, step):
    """Points spaced evenly along a polyline, about `step` apart, ends kept."""
    p = np.asarray(points, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    n = max(1, int(round(d[-1] / step)))
    t = np.linspace(0, d[-1], n + 1)
    return np.column_stack([np.interp(t, d, p[:, i]) for i in range(3)])


def quaternion(R):
    """(n,3,3) rotation matrices to (n,4) xyzw quaternions."""
    m = np.asarray(R, float)
    q = np.empty((len(m), 4))
    t = np.stack([1 + m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] + m[:, 1, 1] - m[:, 2, 2],
                  1 - m[:, 0, 0] - m[:, 1, 1] + m[:, 2, 2], 1 + m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2]], 1)
    k = t.argmax(1)
    for c in range(4):
        i = np.where(k == c)[0]
        a = m[i]
        if c == 0:
            v = [t[i, 0], a[:, 0, 1] + a[:, 1, 0], a[:, 0, 2] + a[:, 2, 0], a[:, 2, 1] - a[:, 1, 2]]
        elif c == 1:
            v = [a[:, 0, 1] + a[:, 1, 0], t[i, 1], a[:, 1, 2] + a[:, 2, 1], a[:, 0, 2] - a[:, 2, 0]]
        elif c == 2:
            v = [a[:, 0, 2] + a[:, 2, 0], a[:, 1, 2] + a[:, 2, 1], t[i, 2], a[:, 1, 0] - a[:, 0, 1]]
        else:
            v = [a[:, 2, 1] - a[:, 1, 2], a[:, 0, 2] - a[:, 2, 0], a[:, 1, 0] - a[:, 0, 1], t[i, 3]]
        q[i] = np.stack(v, 1)
    return q / np.linalg.norm(q, axis=1, keepdims=True)


# ── the clip test ────────────────────────────────────────────────────────────────────────────

def near_pairs(C, r):
    """Index pairs (i < j) whose bounding spheres touch, by a hashed grid. Big prisms are few, so each size class
    is binned at its own cell size and tested against every smaller class at that size."""
    order = np.argsort(-r)
    out = []
    cls = np.floor(np.log2(np.maximum(r, 1e-3))).astype(int)
    for c in np.unique(cls):
        big = np.where(cls == c)[0]
        pool = np.where(cls <= c)[0]
        size = 2.0 ** (c + 1) * 2.0
        key = lambda g: (g[:, 0] * 73856093) ^ (g[:, 1] * 19349663) ^ (g[:, 2] * 83492791)
        G = np.floor(C[pool] / size).astype(np.int64)
        K = key(G)
        s = np.argsort(K, kind="stable")
        K, P = K[s], pool[s]
        gb = np.floor(C[big] / size).astype(np.int64)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    kk = key(gb + np.array([dx, dy, dz]))
                    lo, hi = np.searchsorted(K, kk, "left"), np.searchsorted(K, kk, "right")
                    n = hi - lo
                    if not n.sum():
                        continue
                    i = np.repeat(big, n)
                    start = np.repeat(lo - np.r_[0, np.cumsum(n)[:-1]], n)
                    j = P[np.arange(n.sum()) + start]
                    ok = (i != j) & (((C[i] - C[j]) ** 2).sum(1) < (r[i] + r[j]) ** 2)
                    out.append(np.column_stack([np.minimum(i, j)[ok], np.maximum(i, j)[ok]]))
    del order
    return np.unique(np.concatenate(out), axis=0) if out else np.zeros((0, 2), int)


def overlaps(C, R, H, pairs, slack=0.02):
    """Penetration depth of each pair of oriented boxes (15-axis separating-axis test); <= 0 means apart or flush."""
    i, j = pairs[:, 0], pairs[:, 1]
    d = C[j] - C[i]
    A, B, a, b = R[i], R[j], H[i], H[j]
    depth = np.full(len(pairs), np.inf)

    def axis(L):
        n = np.linalg.norm(L, axis=1)
        ok = n > 1e-6
        L = L / np.where(ok, n, 1)[:, None]
        ra = (np.abs(np.einsum("nk,nkm->nm", L, A)) * a).sum(1)
        rb = (np.abs(np.einsum("nk,nkm->nm", L, B)) * b).sum(1)
        g = ra + rb - np.abs((d * L).sum(1))
        np.minimum(depth, np.where(ok, g, np.inf), out=depth)

    for k in range(3):
        axis(A[:, :, k])
        axis(B[:, :, k])
    for k in range(3):
        for m in range(3):
            axis(np.cross(A[:, :, k], B[:, :, m]))
    return depth - slack


def span(at, R, size):
    """How near to the middle a box comes, and how far from it: its nearest point and its furthest corner. Not a ball round its centre, which
    calls a long tile lying flat on the ground too deep. `R` holds the box's axes in its columns, as `frame` makes them."""
    c, half = np.abs(np.asarray(R, float).T @ np.asarray(at, float)), 0.5 * np.maximum(0.5, np.asarray(size, float))
    return float(np.linalg.norm(np.maximum(c - half, 0))), float(np.linalg.norm(c + half))


class World:
    def __init__(self, seed, nucleus=392.0, membrane=1200.0, margin=24.0):
        self.rng = np.random.default_rng(seed)
        self.inner, self.outer = nucleus + margin, membrane - margin
        self.c, self.R, self.s, self.dom, self.kind, self.tag = [], [], [], [], [], []
        self.sites = []
        self.part = "world"
        self.outside = 0
        self.refused = {}                                      # {part: prisms that did not fit between core and wall}
        self.crushed = {}                                      # part: how many of its prisms `settle` took out for clipping

    # ── laying ──
    def add(self, at, R, size, dom=BLUE, kind=PLAIN):
        if dom not in (*TEAMS, BLUE):
            # The game throws at the first such prism and lays nothing after it: the world stands half built, with no other sign.
            raise ValueError(f"part '{self.part}': a prism of colour {dom!r}, which is no team. Pass JADE, RUBY, GOLD or BLUE")
        at = np.asarray(at, float)
        near, far = span(at, R, size)
        if near < self.inner or far > self.outer:
            self.outside += 1
            self.refused[self.part] = self.refused.get(self.part, 0) + 1
            return False
        self.c.append(at)
        self.R.append(np.asarray(R, float))
        self.s.append(np.maximum(0.5, np.asarray(size, float)))
        self.dom.append(int(dom))
        self.kind.append(int(kind))
        self.tag.append(self.part)
        return True

    def rod(self, points, width, height, step, dom=BLUE, kind=PLAIN, normal=None, fill=0.86, closed=False, taper=None):
        """One prism per step along a curve. `normal` is a vector, or a function of the point, that the flat face looks
        along. `dom`/`kind` may be functions of (k, n). `taper(t)` scales the section, t in 0..1."""
        p = np.asarray(points, float)
        if closed:
            p = np.vstack([p, p[:1]])
        p = resample(p, step)
        n = len(p) - 1
        for k in range(n):
            ab = p[k + 1] - p[k]
            L = np.linalg.norm(ab)
            mid = (p[k] + p[k + 1]) / 2
            nn = normal(mid) if callable(normal) else normal
            f = taper((k + 0.5) / n) if taper else 1.0
            self.add(mid, frame(ab, nn), (width * f, height * f, L * fill),
                     dom(k, n) if callable(dom) else dom, kind(k, n) if callable(kind) else kind)

    def ring(self, centre, axis, radius, width, height, count, dom=BLUE, kind=PLAIN, fill=0.86, face="out"):
        """A closed ring of `count` prisms. face="out": the flat side looks away from the centre; "axis": along the axis."""
        u, v = tangent_pair(axis)
        centre = np.asarray(centre, float)
        a = np.arange(count) * 2 * math.pi / count
        L = 2 * radius * math.sin(math.pi / count) * fill
        for k, t in enumerate(a):
            out = u * math.cos(t) + v * math.sin(t)
            along = -u * math.sin(t) + v * math.cos(t)
            self.add(centre + out * radius, frame(along, out if face == "out" else unit(axis)), (width, height, L),
                     dom(k, count) if callable(dom) else dom, kind(k, count) if callable(kind) else kind)

    def plate(self, at, normal, along, size, dom=BLUE, kind=PLAIN):
        """A flat prism: `size` = (width, thickness, length), its face along `normal`, its length along `along`."""
        return self.add(at, frame(along, normal), size, dom, kind)

    def sow(self, at, up, kind=BED):
        d = float(np.linalg.norm(at))
        if self.inner < d < self.outer:
            self.sites.append((np.asarray(at, float), unit(up), int(kind)))

    # ── finishing ──
    def arrays(self):
        s = np.array(self.s)
        return np.array(self.c), np.array(self.R), s, np.array(self.dom), np.array(self.kind)

    def half(self):
        """Half extents as drawn: a shield is an octahedron three times the box (Docs/ECOSYSTEM.md 35), tested here by
        its circumscribing box at two thirds, which its faces fill where neighbours meet them."""
        s = np.array(self.s)
        k = np.where(np.array(self.kind) >= SHIELDED, SHIELD_REACH * 2 / 3, 1.0)
        return s / 2 * k[:, None]

    def clips(self):
        C, R, _s, _d, _k = self.arrays()
        H = self.half()
        pairs = near_pairs(C, np.linalg.norm(H, axis=1))
        if not len(pairs):
            return pairs
        return pairs[overlaps(C, R, H, pairs) > 0]

    def settle(self, shrink=0.82, rounds=3):
        """Make the world flush: in every clipping pair the LATER prism yields, so lay the important parts first.
        Returns {shrunk, removed}."""
        touched = set()
        removed = 0
        for turn in range(rounds + 8):
            bad = self.clips()
            if not len(bad):
                break
            losers = np.unique(bad[:, 1])
            if turn < rounds:
                for i in losers:
                    self.s[i] = np.maximum(0.5, self.s[i] * shrink)
                    touched.add(id(self.c[i]))
            else:
                gone = set(losers.tolist())
                removed += len(gone)
                for i in gone:
                    self.crushed[self.tag[i]] = self.crushed.get(self.tag[i], 0) + 1
                keep = [i for i in range(len(self.c)) if i not in gone]
                for name in ("c", "R", "s", "dom", "kind", "tag"):
                    col = getattr(self, name)
                    setattr(self, name, [col[i] for i in keep])
        return {"shrunk": len(touched), "removed": removed}

    def balance(self):
        """Give the three teams the same volume: the heavier teams' prisms are made thinner (local y), never moved, so
        a flush world stays flush. Returns the factors; far from 1 means the layout itself is one-sided."""
        s, d = np.array(self.s), np.array(self.dom)
        want = min(v for k, v in self.by_domain().items() if k in TEAMS)
        out = {}
        for team in TEAMS:
            mine = d == team
            lo, hi = 0.2, 1.0
            for _ in range(40):
                f = (lo + hi) / 2
                v = (s[mine, 0] * np.maximum(0.5, s[mine, 1] * f) * s[mine, 2]).sum()
                lo, hi = (f, hi) if v < want else (lo, f)
            out[team] = round(hi, 3)
            s[mine, 1] = np.maximum(0.5, s[mine, 1] * hi)
        self.s = list(s)
        return out

    def crowd(self, reach=200.0, seed=1, samples=400):
        """The most prisms any point of the cell has within `reach`: those whose colliders are live round a vessel."""
        C = np.array(self.c)
        at = C[np.random.default_rng(seed).integers(0, len(C), samples)]
        return int(max(((C - p) ** 2).sum(1).__lt__(reach ** 2).sum() for p in at))

    def volume(self):
        return float(np.prod(np.array(self.s), axis=1).sum())

    def by_domain(self):
        v = np.prod(np.array(self.s), axis=1)
        d = np.array(self.dom)
        return {k: float(v[d == k].sum()) for k in (JADE, RUBY, GOLD, BLUE)}


# ── the bake (PrismLayoutBakeFormat, version 1) ──────────────────────────────────────────────

MAGIC, VERSION = 0x4C505343, 1


def fnv(data):
    h = 14695981039346656037
    for b in data:
        h = ((h ^ b) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return h


def encode(world, key):
    """The .bytes the game reads. The fingerprint is the FNV-1a of the world's name, which the prefab also carries."""
    C, R, s, dom, kind = world.arrays()
    q = quaternion(R)
    n, m = len(C), len(world.sites)
    head = struct.pack("<IHHQQii", MAGIC, VERSION, 0, fnv(key.encode()), 0, n, m)
    planes = np.concatenate([C.T, q.T, s.T]).astype("<f4").tobytes()
    body = planes + dom.astype(np.uint8).tobytes() + kind.astype(np.uint8).tobytes()
    if m:
        P = np.array([x[0] for x in world.sites])
        U = np.array([x[1] for x in world.sites])
        body += np.concatenate([P.T, U.T]).astype("<f4").tobytes() + bytes(x[2] for x in world.sites)
    return head + body


def decode(data):
    """{pos, quat, size, dom, kind, sites} of any bake, the shipped generators' included."""
    magic, ver, _r, _fp, _src, n, m = struct.unpack_from("<IHHQQii", data)
    assert magic == MAGIC and ver == VERSION
    f = np.frombuffer(data, "<f4", n * 10, 32).reshape(10, n)
    at = 32 + n * 40
    dom = np.frombuffer(data, np.uint8, n, at)
    kind = np.frombuffer(data, np.uint8, n, at + n)
    at += 2 * n
    g = np.frombuffer(data, "<f4", m * 6, at).reshape(6, m) if m else np.zeros((6, 0))
    k = np.frombuffer(data, np.uint8, m, at + m * 24) if m else np.zeros(0)
    return {"pos": f[:3].T, "quat": f[3:7].T, "size": f[7:].T, "dom": dom, "kind": kind,
            "sites": [(g[:3, i], g[3:, i], int(k[i])) for i in range(m)]}
