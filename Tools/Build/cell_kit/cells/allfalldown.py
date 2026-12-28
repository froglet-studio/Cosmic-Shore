"""It is some children and they are all in a ring and they are about to fall over.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "allfalldown"
SEED = 3067
NAME = "It Is Only About Falling Over"
DESCRIPTION = "It is a ring, and it is all children, and they are holding hands, and they are going round and round, and it is getting faster. And their hair is all going out. And there is a tree in the middle, or there is a rose, and they have all got flowers in their pockets. And in a minute they are all going to fall down. They all know. That is why they are laughing. And a man on the bus told me that it is about the plague. He said, that is the spots, and that is the sneezing, and then you are all dead. And I went and looked, and it is not! Nobody said so for three hundred years. And in the other countries they do not sneeze, they go cuckoo, or it is an egg. And there is another verse, and it says that the cows are in the meadow, and then you all jump up again. He did not know that one. He had left it at the bit where they are lying down. And if you hold on tight and you lean back, then you can go much faster than you can on your own. It is because you are holding each other in. If one of you lets go, then everybody goes. So it is a good thing to do it on the grass. And there is one who is very little, and her feet have come off the ground."
SUBJECT = "Ring a ring o' roses, Ring around the rosie, children in a ring falling down, plague myth, centripetal"
ORIGIN = {
    "maker": "nobody who had the plague",
    "today": "her feet have come off the ground",
    "needs": "nobody to let go",
}
GRASS, THEM, ROSE = W.TEAMS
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
    r2 = np.random.default_rng(11)
    N = 9                                                                    # it is a ring, and it is all children
    R = 830
    tips = []
    for k in range(N):
        g = math.tau * k / N - math.pi / 2 + 0.35
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        little = k == 0
        up = W.unit(UP * 0.86 + o * 0.50 - t * 0.12)                         # and you lean back
        c = o * (R - 150) + UP * (-560 if not little else -330)
        if little:                                                           # and her feet have come off the ground
            up = W.unit(-o * 0.80 + UP * 0.42)
            c = o * (R + 190) + UP * -260
        K = 2.3 + 0.25 * (k % 3) if not little else 1.9
        dom = THEM if k % 3 != 1 else ROSE
        man(w, c, up, -o, dom, K, ((0.95, 0.55), (0.95, 0.55)), 0.55, part="all children")
        if k % 2 == 0:
            for m in range(5):
                r = (66 - 8 * m) * K
                n = round(math.tau * r / 40)
                a1, a2 = W.tangent_pair(up)
                for i in range(n):
                    a = math.tau * i / n
                    v = a1 * math.cos(a) + a2 * math.sin(a)
                    fill(w, c + up * (26 + 17 * m) * K + v * r - t * (5 - m) * 9, v + up * 0.5, up - v * 0.5, (math.tau * r / n * 0.92, 11, 40), W.BLUE if m == 0 else dom, "a frock", 424, 1172)
        hd = c + up * 138 * K
        for j in range(5):                                                   # and their hair is all going out
            for i in range(5):
                q = hd + (o * 0.7 - t * 0.7) * (30 + 26 * i) + UP * (30 * (j - 1.5) - 3 * i * i) + o * 14 * j
                fill(w, q, UP, o - t - UP * 0.12 * i, (15, 13, 25), ROSE if k % 3 != 1 else THEM, "their hair", 424, 1172)
        s = np.cross(up, -o)
        tips.append((c + up * 118 * K, s, K))
    for k in range(N):                                                       # and they are holding hands
        a, b = tips[k][0], tips[(k + 1) % N][0]
        L = np.linalg.norm(b - a)
        n = max(3, round(L / 44))
        for i in range(n):
            u = (i + 0.5) / n
            q = a * (1 - u) + b * u - UP * 70 * math.sin(math.pi * u)
            fill(w, q, UP, b - a - UP * 220 * math.cos(math.pi * u), (34, 34, L / n * 0.95), W.BLUE if abs(u - 0.5) < 0.1 else THEM if k % 3 != 1 else ROSE, "holding hands", 424, 1172)
    hill = lambda x, z: -640 + 60 * math.exp(-(x * x + z * z) / 500 ** 2) + 12 * math.sin(x / 90 + z / 130)
    for i in range(-17, 18):                                                 # so it is a good thing to do it on the grass
        for j in range(-17, 18):
            x, z = 55 * i, 55 * j
            rr = math.hypot(x, z)
            if rr > 930:
                continue
            fill(w, P(x, hill(x, z), z), P(0.0005 * x, 1, 0.0005 * z), X, (52, 12, 52), W.BLUE if abs(rr - 650) < 30 else GRASS, "the grass", 424, 1172)
            if (i * 5 + j * 3) % 13 == 0:
                for m in range(2):
                    fill(w, P(x, hill(x, z) + 26 + 24 * m, z), X, UP + X * 0.3 * m, (15 - 6 * m, 9, 26), GRASS, "the grass", 424, 1172)
    for k in range(5):                                                       # or there is a rose
        g0 = math.tau * k / 5
        for m in range(3):
            r = 432 + 34 * m
            for i in range(8 - m):
                for j in range(5):
                    a = g0 + 0.62 * m + (i - 3.5 + m / 2) * 0.135
                    v = (j + 0.5) / 5
                    y = -380 + 330 * v + 60 * m * 0
                    edge = abs(i - 3.5 + m / 2) / 4
                    if v > 1.02 - 0.55 * edge ** 2:
                        continue
                    rr = r + 100 * v ** 2 - 170 * (1 - v) ** 2
                    o = P(math.cos(a), 0, math.sin(a))
                    q = o * rr + UP * y
                    if np.linalg.norm(q) < 424:
                        q = q * 426 / np.linalg.norm(q)
                    if o[2] < -0.3 and y > -170:
                        continue
                    fill(w, q, o - UP * 0.4, UP + o * (0.4 + 0.5 * v), (0.135 * rr * 0.93, 12, 68), W.BLUE if v > 0.85 else ROSE, "a rose", 424, 1172)
    for k in range(60):                                                      # and they have all got flowers in their pockets
        g = math.tau * ((k * 0.618) % 1)
        rr = 480 + 420 * ((k * 0.7549) % 1)
        y = 120 + 520 * ((k * 0.5698) % 1)
        q = P(rr * math.cos(g), y, rr * math.sin(g))
        a1, a2 = W.tangent_pair(W.unit(P(math.sin(k), 1, math.cos(k))))
        for i in range(5):
            a = math.tau * i / 5
            v = a1 * math.cos(a) + a2 * math.sin(a)
            fill(w, q + v * 20, np.cross(a1, a2), v, (19, 7, 24), W.BLUE if k % 3 == 0 else ROSE, "a pocket full", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "limb", "all children", "holding hands", "their hair", "a frock", "a rose", "a pocket full", "the grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 480, -1070], [0, -160, 0], 118),
    "above": eye([80, 1090, -330], [0, -100, 0], 108),
    "little": eye([240, 60, -1140], [280, -260, -700], 100),
    "side": eye([-1060, 260, 300], [0, -80, 0], 108),
}
PARTS = {"nucleus": "Bullfighter", "membrane": "Blossom", "cytoplasm": ("Rose", "even"), "sky": "Nurserywindow"}
FLORA = [
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Helix", "Charge", 4), ("Colinus", "Time", 4), ("Meleagris", "Space", 4), ("Gallus", "Mass", 4), ("Micromys", "Space", 4))]
HIVES = []
