"""Everything here was one flat sheet once. Three flights of paper, each caught at four moments of the same folding: the creased
square, the kite, the bird base with its two long points, and the crane with its wings let down. They follow one line round the
world. Under them the ground is a sheet as well, creased into a globe of peaks and valleys, and paper darts fill the wind.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "cranes"
SEED = 12
NAME = "Paper Cranes"
DESCRIPTION = "Flat sheets fold themselves into cranes, and every stage of the folding hangs in one long flight round a creased globe. Dive between the wings, slip under a neck, and skim the valleys of the folded ground."
ORIGIN = {
    "maker": "grown: a bud packed flat along its creases, the way a beetle folds a wing, that opens and folds again as it dries",
    "today": "the world lays it whole; swifts, terns and hummingbirds fly among the cranes",
    "needs": "a plant that grows as a sheet and then folds, its prisms turning together about a crease",
}
STAGES = 12          # three flights of four


def seam(t):
    a = t * math.tau
    return W.unit(np.array([0.74 * math.cos(a) + 0.26 * math.cos(3 * a), 0.74 * math.sin(a) - 0.26 * math.sin(3 * a), 0.877 * math.sin(2 * a)]))


def places():
    T = np.linspace(0, 1, 6001)
    P = np.array([seam(t) for t in T])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    out = []
    for k in range(STAGES):
        t = np.interp((k + 0.5) / STAGES * s[-1], s, T)
        up = seam(t)
        fwd = seam(t + 0.002) - seam(t - 0.002)
        fwd = W.unit(fwd - up * (fwd @ up))
        out.append((up, fwd, np.cross(up, fwd)))
    return out


PLACES = places()


class Paper:
    """A folded thing: named corners in its own frame (forward, up, side), and faces between them."""

    def __init__(self, w, at, fwd, up, side, size, dom):
        self.w, self.at, self.B, self.size, self.dom = w, at, np.array([fwd, up, side]), size, dom

    def p(self, c):
        return self.at + np.asarray(c, float) * self.size @ self.B

    def face(self, *corners, other=False, lane=15.0, along=None, border=5.0):
        """The paper's own colour with a pale edge, or its pale back with a coloured one."""
        dom = W.BLUE if other else self.dom
        D.facet(self.w, [self.p(c) for c in corners], (lambda i, j: dom if i >= 0 else self.dom if other else W.BLUE), lane=lane, border=border,
                along=None if along is None else np.asarray(along, float) @ self.B)

    def crease(self, a, b, wide=7.0):
        a, b = self.p(a), self.p(b)
        n = max(1, round(np.linalg.norm(b - a) / 34))
        self.w.rod([a, b], wide, wide * 0.7, np.linalg.norm(b - a) / n, W.BLUE, normal=self.B[1], fill=0.9)


def both(z, *corners):
    """The same corners on the side z = 1 or -1, in the turn that keeps a face the same way out."""
    c = [(x, y, s * z) for x, y, s in corners]
    return c if z > 0 else c[::-1]


def square(q):
    """The sheet, open: eight faces, up along the folds that will be ridges and down along the valleys."""
    q.w.part = "sheet"
    rim = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    pts = [(0.72 * x, 0.17 if i % 2 else -0.08, 0.72 * z) for i, (x, z) in enumerate(rim)]
    for i in range(8):
        q.face((0, 0.02, 0), pts[i], pts[(i + 1) % 8], other=i % 4 == 3)
        q.crease((0.0, 0.02, 0.0) if i % 2 else (0.06 * rim[i][0], 0.02, 0.06 * rim[i][1]), pts[i])


def kite(q):
    """Two corners brought to the middle: a long diamond with its flaps not yet flat."""
    q.w.part = "kite"
    nose, tail = (0.98, 0.10, 0), (-0.92, 0.10, 0)
    for z in (1, -1):
        wing = (0.18, 0.02, 0.42 * z)
        q.face(*both(z, (0.98, 0.10, 0), (-0.92, 0.10, 0), (0.18, 0.02, 0.42)))
        q.face(*both(z, (0.94, 0.14, 0.02), (0.18, 0.06, 0.44), (0.06, 0.40, 0.20)), other=True)
        q.face(*both(z, (-0.88, 0.14, 0.02), (0.06, 0.40, 0.20), (0.18, 0.06, 0.44)))
        q.crease(wing, (0.06, 0.41, 0.20 * z))
    q.crease(nose, tail)


def base(q):
    """The bird base: two long points that will be neck and tail, and two flaps, half lowered, that will be wings."""
    q.w.part = "base"
    for z in (1, -1):
        q.face(*both(z, (0.98, 0.34, 0.015), (0.0, 0.16, 0.10), (0.0, -0.14, 0.03)))
        q.face(*both(z, (-0.98, 0.34, 0.015), (0.0, -0.14, 0.03), (0.0, 0.16, 0.10)))
        q.face(*both(z, (0.27, 0.18, 0.12), (-0.27, 0.18, 0.12), (0.0, 0.78, 0.46)), other=False)
        q.crease((0.0, 0.18, 0.12 * z), (0.0, 0.76, 0.46 * z))
    q.crease((0.04, 0.20, 0), (1.0, 0.36, 0))
    q.crease((-0.04, 0.20, 0), (-1.0, 0.36, 0))


def crane(q):
    """The crane: a hump, two wings creased down their middle, a neck with its head turned down, and a tail."""
    q.w.part = "crane"
    for z in (1, -1):
        tip = (-0.10, 0.40, 1.10)
        q.face(*both(z, (0.34, 0.08, 0.09), (-0.02, 0.17, 0.10), tip), along=(0, 0, 1))
        q.face(*both(z, (-0.05, 0.17, 0.10), (-0.40, 0.08, 0.09), tip), along=(0, 0, 1))
        q.crease((-0.03, 0.19, 0.11 * z), (-0.10, 0.42, 1.10 * z), 9)
        q.w.part = "body"
        q.face(*both(z, (0.32, 0.05, 0.06), (-0.36, 0.05, 0.06), (-0.02, -0.20, 0.012)))
        q.face(*both(z, (0.22, 0.13, 0.05), (0.0, 0.36, 0.012), (-0.26, 0.13, 0.05)), other=True)
        q.face(*both(z, (0.36, 0.13, 0.025), (0.22, -0.05, 0.16), (0.84, 0.53, 0.085), (0.88, 0.67, 0.025)), lane=11, border=0, along=(0.52, 0.56, 0))
        q.face(*both(z, (-0.42, 0.13, 0.025), (-1.02, 0.72, 0.025), (-0.98, 0.58, 0.075), (-0.24, -0.05, 0.16)), lane=11, border=0, along=(-0.58, 0.58, 0))
        q.w.part = "crane"
    q.w.part = "body"
    q.crease((0.86, 0.69, 0), (1.10, 0.50, 0), 15)
    q.crease((0.34, 0.14, 0), (0.83, 0.69, 0), 8)
    q.crease((-0.40, 0.14, 0), (-0.99, 0.73, 0), 8)


def flights(w):
    for k, (up, fwd, side) in enumerate(PLACES):
        stage = k % 4
        make, size, r = ((square, 290, 770), (kite, 330, 775), (base, 350, 740), (crane, 400, 725))[stage]
        roll = (0.16, -0.22, 0.12, -0.18)[stage]
        u, s = up * math.cos(roll) + side * math.sin(roll), side * math.cos(roll) - up * math.sin(roll)
        make(Paper(w, up * r, fwd, u, s, size, W.TEAMS[k // 4]))
        w.sow(up * (r + 0.46 * size), up, W.CLIMB)
        w.sow(up * (r - 0.30 * size), -up, W.WATER)


def globe(w):
    """The creased ground: a ball of triangles whose corners take three heights by turns, so every edge is a fold."""
    import itertools
    g = (1 + 5 ** 0.5) / 2
    ico = [W.unit(np.array(p, float)) for a, b in itertools.product((1, -1), (g, -g)) for p in ((0, a, b), (a, b, 0), (b, 0, a))]
    faces = [t for t in itertools.combinations(range(12), 3) if all(ico[a] @ ico[b] > 0.4 for a, b in itertools.combinations(t, 2))]
    f = 6
    heights = {0: 506.0, 1: 436.0, 2: 432.0}
    n = 0
    w.part = "ground"
    for t in faces:
        A, B, C = (ico[i] for i in t)
        if np.cross(B - A, C - A) @ A < 0:
            B, C = C, B

        def at(i, j):
            d = W.unit(A * (f - i - j) + B * i + C * j)
            return d * heights[(i - j) % 3]
        for i in range(f):
            for j in range(f - i):
                tris = [((i, j), (i + 1, j), (i, j + 1))] + ([((i + 1, j), (i + 1, j + 1), (i, j + 1))] if i + j < f - 1 else [])
                for m, tri in enumerate(tris):
                    P = [at(*c) for c in tri]
                    if min(np.linalg.norm(p) for p in P) < 424:
                        continue
                    top = next(c for c in tri if (c[0] - c[1]) % 3 == 0)         # six faces share a peak and its colour
                    own = W.TEAMS[int(sum(np.floor(at(*top) / 97.0 + 0.5))) % 3]
                    D.facet(w, P, (lambda a, b, own=own, m=m: own if a >= 0 and not m else W.BLUE if a >= 0 else own), lane=20, thick=3, inset=3.5, border=5)
                    n += 1
        for i in range(f + 1):
            for j in range(f + 1 - i):
                if (i - j) % 3 == 0 and (i * 7 + j) % 4 == 0 and 0 < i < f and 0 < j < f - i:
                    w.sow(at(i, j) * 1.004, W.unit(at(i, j)), W.BED)
    return n


def darts(w, rng):
    """Folded darts in loose skeins, all flying the way the great flight goes."""
    room = D.Room(w)
    line = np.array([seam(t) for t in np.linspace(0, 1, 300)])
    n = 0
    for _ in range(5000):
        p = W.unit(rng.normal(size=3)) * rng.uniform(560, 1120)
        size = rng.uniform(34, 62)
        if n == 72 or not room.free(p, size * 0.75 + 8):
            continue
        i = (line @ W.unit(p)).argmax()
        up = W.unit(p)
        fwd = line[(i + 3) % 300] - line[i]
        fwd = W.unit(fwd - up * (fwd @ up) + up * rng.uniform(-0.25, 0.25))
        up = W.unit(up - fwd * (up @ fwd))
        q = Paper(w, p, fwd, up, np.cross(up, fwd), size, W.TEAMS[n % 3])
        w.part = "dart"
        for z in (1, -1):
            q.face(*both(z, (1.0, 0.0, 0.03), (-0.7, 0.06, 0.06), (-0.7, 0.20, 0.62)), lane=10, border=0, along=(1, 0, 0.18 * z))
            q.face(*both(z, (0.8, -0.05, 0.02), (-0.7, -0.34, 0.02), (-0.7, -0.02, 0.05)), other=True, lane=9, border=0)
        room.see()
        n += 1


def build(w):
    flights(w)
    globe(w)
    darts(w, np.random.default_rng(SEED))


_u, _f, _s = PLACES[3]
_near = lambda v: [float(round(x)) for x in v]
SHOTS = {
    "whole": {"azimuth": 32, "elevation": 24, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 72},
    "crane": {"pos": _near(_u * 1090 + _f * 330 - _s * 300), "target": _near(_u * 740 - _f * 20), "fov": 80},
    "under": {"pos": _near(_u * 560 - _f * 420 - _s * 60), "target": _near(_u * 760 + _f * 80), "fov": 84},
    "base": {"pos": _near(PLACES[2][0] * 930 + PLACES[2][1] * 330 + PLACES[2][2] * 320), "target": _near(PLACES[2][0] * 740), "fov": 78},
    "ground": {"pos": _near(PLACES[0][0] * 560 + PLACES[0][2] * 150), "target": _near(PLACES[0][0] * 440 - PLACES[0][2] * 200), "fov": 84},
}
PARTS = {"nucleus": "Windcups", "membrane": "Iusuallycutitup", "cytoplasm": ("Parade", "streams"), "sky": "Pagodas"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.0},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.7},
    {"species": "StarMoss", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.6},
    {"species": "Saxifrage", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Time"), ("Swift", "Time"), ("Swift", "Space"), ("Hummingbird", "Charge"), ("Heron", "Time"), ("Silkmoth", "Mass"))]
HIVES = []
