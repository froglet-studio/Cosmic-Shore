"""He is lying on his back on some nails, and he has got a book.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "allofthematonce"
SEED = 3038
NAME = "One of Them Would Have Been Terrible"
DESCRIPTION = "It is a bed and it is all nails, and they are pointing up, and there are two thousand. And he has got only his shorts on. And he lies down on it! He does it very slowly, and he does his bottom first. And he says, ah. And I had a look underneath, and there is not a hole in him, there are only some dots. And I said, does it hurt? And he said, it is like a very stiff hairbrush. And he said, would you like to stand on just one? And I said, no. That is it, he said. That is all of it. If you have got one nail then it has got to hold up the whole of you, and it can not, so it comes in. But if you have got two thousand then they only have to hold up one apple each. And anybody can hold up an apple. They are all sharing. They do not even know that it is a man. And then a lady put a big stone on top of him, and she hit it with a hammer. And it went into bits! And he turned over the page. It is the getting up that is hard, he said. Because there is a bit in the middle where there are not very many of them, and it is all elbow."
SUBJECT = "a bed of nails, pressure shared over many points, a man lying reading, paving slab broken by sledgehammer on his chest"
ORIGIN = {
    "maker": "two thousand nails, and they are all sharing",
    "today": "the stone has gone into bits and he has turned over the page",
    "needs": "somebody to help him with the getting up",
}
NAILS, HIM, STONE = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    top = lambda x: float(np.interp(x, [-900, -640, -400, 0, 380, 700, 1000], [-300, -330, -478, -500, -470, -440, -430]))
    for i in range(-21, 22):                                                 # it is a bed and it is all nails, and they are pointing up
        for j in range(-9, 10):
            x, z = 44.0 * i, 44.0 * j
            y1 = min(top(x), -math.sqrt(max(0, 474 ** 2 - x * x - z * z)) if x * x + z * z < 474 ** 2 else 9e9) - 10
            y0 = -790
            if (i + j) % 2:
                continue
            for m in range(4):
                v = (m + 0.5) / 4
                r = 17 * (1 - 0.72 * v)
                fill(w, P(x, y0 + (y1 - y0) * v, z), Z, UP, (r, r, (y1 - y0) / 4 * 0.93), NAILS, "nails", 422, 1172)
            fill(w, P(x, y1 + 6, z), Z, UP, (6, 6, 10), W.BLUE, "nails", 422, 1172)
    for i in range(-17, 18):                                                 # that is the bed
        for j in range(-8, 9):
            fill(w, P(57 * i, -806, 54 * j), UP, X, (54, 14, 51), W.BLUE if abs(i) == 17 or abs(j) == 8 else NAILS, "bed", 422, 1172)
    for x in (-920, 920):
        for z in (-400, 400):
            for m in range(3):
                fill(w, P(x * 0.9, -850 - 50 * m, z), X, UP, (54, 54, 46), W.BLUE, "bed", 422, 1172)
    # and he has got only his shorts on. The middle of him is his tummy
    tube(w, [P(-450, -40, 0), P(-560, -60, 0), P(-690, -80, 0), P(-770, -100, 0)], [330, 296, 196, 92], HIM, "him", 30, 48)
    tube(w, [P(420, -120, 0), P(500, -150, 0), P(590, -190, 0)], [320, 276, 236], STONE, "his shorts", 28, 46, lambda u, g: W.BLUE if u > 1.7 or int(g / math.tau * 12) % 3 == 0 else STONE)
    for e in (-1, 1):                                                        # he has got one knee up
        up = 330 if e > 0 else 0
        tube(w, [P(590, -230, 120 * e), P(740, -250 + 0.9 * up, 128 * e), P(880, -330 + 0.35 * up, 130 * e), P(950 - 0.2 * up, -360 - 0.1 * up, 130 * e)], [116, 88, 68, 46], HIM, "his legs", 13, 44)
        for k in range(5):
            fill(w, P(985 - 0.25 * up, -330 - 0.1 * up + 22 * k, 130 * e), X, Z, (20, 40, 72 - 8 * k), W.BLUE, "his feet", 422, 1172)
        for i in range(24):
            g = math.tau * i / 24
            fill(w, P(596, -230 + 122 * math.sin(g), 120 * e + 122 * math.cos(g)), P(0, math.sin(g), math.cos(g)), X, (29, 14, 40), STONE, "his shorts", 422, 1172)
    hd = P(-900, 0, 0)
    for q in W.fibonacci(170):
        face = q @ W.unit(P(0.15, 1, 0))
        fill(w, hd + q * P(126, 142, 120), q, W.tangent_pair(q)[0], (38, 15, 38), W.BLUE if q[0] < -0.25 and face < 0.35 else HIM, "his head", 422, 1172)
    for e in (-1, 1):
        fill(w, hd + P(26, 136, 48 * e), UP, X, (20, 16, 20), W.BLUE, "his head", 422, 1172)
        a = P(-690, 90, 215 * e)                                             # and he has got a book
        tube(w, [a, P(-560, 330, 270 * e), P(-690, 560, 190 * e), P(-740, 650, 130 * e)], [74, 60, 52, 38], HIM, "his arms", 11, 40)
    for e in (-1, 1):
        for i in range(5):
            for j in range(6):
                q = P(-770 + 40 * j * 0.42, 610 + 43 * j, 26 * e + 45 * e * i)
                fill(w, q + P(0.0, 0, 0) + X * 10 * math.sin(i * 0.7), P(1, -0.38, 0.2 * e), P(0.38, 1, 0), (42, 12, 40), W.BLUE if j % 2 and 0 < i < 4 else STONE, "a book", 422, 1172)
    r = np.random.RandomState(5)                                             # and she hit it with a hammer. And it went into bits
    for k in range(46):
        x, z = -330 + 660 * ((k * 0.7549) % 1), -300 + 600 * ((k * 0.5698) % 1)
        d = W.unit(P(x, 300 + 260 * ((k * 0.31) % 1), z))
        c = d * (560 + 260 * ((k * 0.417) % 1) * (1 + abs(x) / 500))
        a = W.unit(r.randn(3))
        b = W.tangent_pair(a)[0]
        sz = 40 + 52 * ((k * 0.618) % 1)
        fill(w, c, a, b, (sz, sz * 0.62, sz * 1.2), STONE if k % 5 else W.BLUE, "bits", 422, 1172)
    for e in (-1, 1):
        for i in range(4):
            for j in range(6):
                fill(w, P(e * (250 + 56 * i), 485 + 30 * i * 0.6 + 26 * (e > 0), -140 + 56 * j) * (1.0 if i else 1.0), P(0.25 * e, 1, 0), X, (52, 46, 53), STONE, "a big stone", 430, 1172)
    lady = P(610, -800, 560)                                                 # and then a lady
    man(w, P(560, 60, 420) * 1.0 + P(140, -170, 170), UP, W.unit(P(-0.8, 0, -0.6)), NAILS, 2.0, ((0.8, 1.0), (0.8, 1.0)), 0.4, part="a lady")
    for i in range(10):
        for j in range(4):
            fill(w, P(520 + 56 * j, -150 - 58 * i, 640), Z, UP, (52, 40, 54), W.BLUE if i % 4 == 0 else NAILS, "steps", 422, 1172)
    h0, h1 = P(560, 440, 500), P(190, 800, 180)
    for i in range(17):
        q = h0 + (h1 - h0) * i / 16
        fill(w, q, Z, h1 - h0, (24, 24, 31), W.BLUE, "a hammer", 422, 1172)
    dd = W.unit(h1 - h0)
    hs = W.unit(np.cross(dd, W.unit(P(0.5, 0, -0.9))))
    for i in range(-3, 4):
        for j in (-1, 1):
            for m in (-1, 1):
                fill(w, h1 + hs * 40 * i + np.cross(dd, hs) * 27 * j + dd * 27 * m, hs, dd, (50, 38, 50), NAILS if abs(i) < 3 else W.BLUE, "a hammer", 422, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a book", "his arms", "his head", "his feet", "his legs", "his shorts", "him", "a hammer", "a lady", "limb", "bits", "a big stone", "nails", "bed", "steps")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 60, -1165], [0, 0, 0], 120),
    "book": eye([-420, 640, -920], [-660, 260, 0], 92),
    "nails": eye([160, -480, -1000], [0, -560, 0], 96),
    "above": eye([420, 1000, -420], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Buzzhesaid", "membrane": "Funfair", "cytoplasm": ("Star", "even"), "sky": "Bigtop"}
FLORA = [
    {"species": "Cooksonia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Duskbat", "Time", 4), ("Opabinia", "Mass", 4), ("Ankylosaur", "Charge", 2), ("LaceBug", "Space", 4), ("Kentrosaurus", "Time", 2))]
HIVES = []
