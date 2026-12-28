"""Seven pieces, and there is a cat in there somewhere.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sevenpieces"
SEED = 2959
NAME = "He Only Dropped a Tile"
DESCRIPTION = "He had one square tile, and he was taking it to the king, and he dropped it. It went into seven bits. So he sat down in the road to put it back into a square, and he could not do it. He made a cat. He tried again and he made a boat, and then a man running, and then a goose. He had never made a goose before. He got there in the end, and the king did not want the tile, he wanted the bits. You have to use all seven, and they are not allowed to lie on top of each other. There are two people that are just the same, only one of them has got a foot, and it is all the same bits. Nobody can tell you where the foot came from."
SUBJECT = "Tangram, the seven-piece dissection puzzle of a square into five triangles, a square and a parallelogram, silhouettes of cat, boat and runner, the two monks paradox"
ORIGIN = {
    "maker": "a man who was carrying a tile to the king, and dropped it",
    "today": "he has made a cat, a goose, a boat and somebody running, and no square",
    "needs": "all seven of them, every time, and none on top of another",
}
JADE, RUBY, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)

# the seven, always in this order: two big ones, a middle one, two little ones, the square and the leaning one
SQUARE = [[(0, 0), (4, 0), (2, 2)], [(0, 0), (0, 4), (2, 2)], [(4, 4), (2, 4), (4, 2)], [(4, 0), (4, 2), (3, 1)], [(2, 2), (3, 3), (1, 3)], [(3, 1), (4, 2), (3, 3), (2, 2)], [(0, 4), (2, 4), (3, 3), (1, 3)]]
CAT = [[(0, -1), (0, -5), (2, -3)], [(0, -5), (4, -5), (2, -3)], [(0, -3), (0, -5), (-2, -5)], [(-1, 0), (-1, 2), (0, 1)], [(1, 0), (1, 2), (0, 1)], [(-1, 0), (0, -1), (1, 0), (0, 1)], [(4, -5), (6, -5), (7, -4), (5, -4)]]
GOOSE = [[(0, 0), (4, 0), (2, -2)], [(0, 0), (4, 0), (2, 2)], [(4, 0), (6, 2), (4, 2)], [(-2, 4), (-4, 4), (-3, 3)], [(2, -2), (1, -3), (3, -3)], [(-1, 3), (0, 4), (-1, 5), (-2, 4)], [(0, 0), (-1, 1), (-1, 3), (0, 2)]]
BOAT = [[(0, 0), (0, 4), (2, 2)], [(0, 0), (-2.83, 0), (0, 2.83)], [(0, 4), (0, 6), (-2, 4)], [(-4, 0), (-2, 0), (-3, -1)], [(0, 0), (-1, -1), (1, -1)], [(0, 0), (1, -1), (2, 0), (1, 1)], [(-2, 0), (0, 0), (-1, -1), (-3, -1)]]
RUNNER = [[(0, 0), (0, 4), (-2, 2)], [(0, 0), (-4, 0), (-2, 2)], [(-4, 0), (-6, 0), (-4, -2)], [(0, 0), (2, 0), (1, 1)], [(2, 0), (2, -2), (1, -1)], [(0, 4), (1, 5), (0, 6), (-1, 5)], [(0, 3), (2, 3), (3, 4), (1, 4)]]
PAINT = (JADE, RUBY, GOLD, GOLD, RUBY, GOLD, JADE)


def seven(w, made, c, x, y, k, part, high=25.0, apart=0.0, thick=26.0):
    """One of the pictures. x is across and y is up, k is how big a one is, apart pulls the pieces off each other."""
    n = np.cross(x, y)
    mid = np.mean([np.mean(p, axis=0) for p in made], axis=0)
    for piece, dom in zip(made, PAINT):
        q = np.array(piece, float)
        m = q.mean(0)
        q = ((q - m) * (1 - 9.0 / k / 1.0 * 0.5) + m + (m - mid) * apart) * k
        lo, hi = q[:, 1].min(), q[:, 1].max()
        rows = max(1, round((hi - lo) / high))
        for r in range(rows):
            v = lo + (hi - lo) * (r + 0.5) / rows
            cut = []
            for (ax, ay), (bx, by) in zip(q, np.roll(q, -1, axis=0)):
                if (ay - v) * (by - v) < 0:
                    cut.append(ax + (bx - ax) * (v - ay) / (by - ay))
            if len(cut) < 2 or max(cut) - min(cut) < 8:
                continue
            a, b = min(cut), max(cut)
            bits = max(1, math.ceil((b - a) / 92))
            for i in range(bits):
                fill(w, c + x * (a + (b - a) * (i + 0.5) / bits) + y * v, n, x, ((hi - lo) / rows * 0.86, thick, (b - a) / bits * 0.955), dom, part, 440, 1165)


def build(w):
    seven(w, CAT, np.array([-928.0, 160.0, -300.0]), X, UP, 76.0, "cat", 20.0)
    seven(w, GOOSE, np.array([690.0, -90.0, -300.0]), X, UP, 71.0, "goose", 20.0)
    seven(w, BOAT, np.array([60.0, 545.0, -60.0]), X, UP, 84.0, "boat", 20.0)
    seven(w, RUNNER, np.array([-140.0, -110.0, 800.0]), -X, UP, 92.0, "runner", 23.0)
    seven(w, SQUARE, np.array([-560.0, -610.0, -560.0]), X, Z, 280.0, "tile", 46.0, 0.12, 40.0)
    for k, (x, z) in enumerate(((-150, -960), (190, -945))):                 # the king is the one that is not looking
        man(w, np.array([x, -628.0 if k else -628.0, z]), UP, np.array([1.0, 0, 0.35]) if not k else np.array([0.9, 0, -0.5]), RUBY if k else JADE, 0.92, ((0.9, 0.2), (0.7, 0.5)) if not k else ((0.1, 0.0), (0.1, 0.0)), hat=GOLD if k else None, part="king" if k else "man")
    for i in range(-17, 18):                                                 # the road that he dropped it in
        for j in range(-17, 18):
            p = np.array([57.0 * i + (28 if j % 2 else 0), -668.0 + 6 * math.sin(i * 1.7 + j), 57.0 * j])
            fill(w, p, UP + 0.05 * X * math.sin(i + j), X, (50, 14, 50), W.BLUE if (i * 7 + j * 3) % 5 else JADE, "road", 640, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "king", "limb", "cat", "goose", "boat", "runner", "tile", "road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, 20, 0], 114),
    "cat": eye([-560, 60, -1000], [-700, 20, -300], 84),
    "runner": eye([260, 60, 1165], [-60, 40, 400], 104),
    "tile": eye([420, 260, -980], [-40, -560, -100], 100),
}
PARTS = {"nucleus": "Fortuneteller", "membrane": "Ranuptheclock", "cytoplasm": ("Paw", "even"), "sky": "Catwatch"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crane", "Space", 3), ("Swift", "Space", 3), ("Beetle", "Time", 3))]
HIVES = []
