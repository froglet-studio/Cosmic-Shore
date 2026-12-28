"""It is on the chair, and she has not seen it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehasnotseenit"
SEED = 2987
NAME = "Please Sit Down, Miss"
DESCRIPTION = "It is under the cushion. You can not see it, you can only see a tiny bit of pink. And everybody knows, and nobody is allowed to look. You have to look at your book. She is coming over. She has got her tea. She has put her tea down. And there is one person who has already started, you can hear him trying not to, and it is coming out of his nose. It is only a bag. It is rubber, and it has got a flat neck, and when you squash it the air has got to come out, and there is not enough room, so the two sides go flap flap flap, and that is what it is. A trumpet does the same thing. So does your mouth. There was a Roman emperor who did it to all his guests, and he let them down so slowly that they finished up under the table. She has sat down. And she did not say anything. She just looked at us, and she did it again."
SUBJECT = "Whoopee cushion practical joke: a pink rubber bag with a flat flapping neck under a chair cushion, a teacher about to sit down, air vibrating the neck like a reed, Elagabalus"
ORIGIN = {
    "maker": "the one who is looking very hard at his book",
    "today": "she has put her tea down",
    "needs": "nobody to laugh, and somebody has already started",
}
CHAIR, BAG, MISS = W.TEAMS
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
    n = 760                                                                  # it is only a bag, and all of it is air
    for k, q in enumerate(W.fibonacci(n)):
        if q @ P(0, 0, -1) > 0.90:
            continue
        p = q * P(610, 462, 610)
        o = W.unit(q / P(610, 462, 610))
        fill(w, p, o, W.unit(np.cross(o, UP) + 1e-6 * X), (62, 18, 60), BAG, "bag", 426, 1160)
    for i in range(74):                                                      # the seam
        g = math.tau * i / 74
        q = P(math.cos(g), 0, math.sin(g))
        if q[2] < -0.86:
            continue
        fill(w, q * 652, UP, q, (48, 26, 48), W.BLUE, "seam", 440, 1160)
    for e in (-1, 1):                                                        # and those are the lips of it. They go flap flap flap
        for j in range(12):
            t = j / 11
            half = 240 - 90 * math.sin(math.pi * min(1.0, t * 1.5)) + 90 * max(0.0, t - 0.5)
            z = -556 - 30.0 * j
            for i in range(-6, 7):
                s = i / 6
                gap = 205 * (1 - t) ** 1.4 + 34 + (26 + 40 * t) * (1 + math.sin(7.5 * t + 2.2 * s)) * 0.8
                y = e * gap * math.sqrt(max(0.0, 1 - 0.93 * s * s))
                y += 24 * t * math.sin(9 * t + 1.5 * s)
                fill(w, P(s * half, y, z), P(s * 0.8, e * (1.1 - abs(s) * 0.7), -0.2), Z, (half / 6 * 0.95, 16, 28), W.BLUE if j == 11 else BAG, "lips", 426, 1160)
    for i in range(-10, 11):                                                 # the chair
        for j in range(-10, 11):
            r = math.hypot(i, j)
            if r < 10.4:
                fill(w, P(60 * i, -512, 60 * j + 30), UP, X, (55, 34, 55), W.BLUE if 9.0 < r else CHAIR, "seat", 440, 1160)
    for a in (-1, 1):
        for b in (-1, 1):
            for m in range(7):
                fill(w, P(a * (400 + 12 * m), -566 - 52.0 * m, b * (360 + 12 * m) + 30), P(a, 0, b), P(12 * a, -52, 12 * b), (58, 58, 49), CHAIR if m != 3 else W.BLUE, "legs", 440, 1160)
    for m in range(9):                                                       # and that is Miss. She is sitting down
        t = m / 8
        r = 640 * math.sin(0.42 + 1.12 * (1 - t) ** 0.8) if m else 655
        y = 560 + 58.0 * m
        r = min(r, math.sqrt(1140.0 ** 2 - y * y))
        k = round(math.tau * r / 66)
        for i in range(k):
            g = math.tau * (i + 0.5 * (m % 2)) / k
            o = P(math.cos(g), 0, math.sin(g))
            fold = 1 + 0.05 * math.sin(10 * g)
            fill(w, o * r * fold + P(0, y, 40), o - UP * 0.35, UP - o * 0.3, (math.tau * r / k * 0.88, 20, 54), W.BLUE if m in (0, 2) else MISS, "skirt", 440, 1160)
    for m in range(4):
        r = 560 - 140 * m
        k = max(6, round(math.tau * r / 74))
        for i in range(k):
            g = math.tau * i / k
            q = P(r * math.cos(g), 545 - 16 * m, r * math.sin(g) + 40)
            fill(w, q, -UP, P(math.cos(g), 0, math.sin(g)), (math.tau * r / k * 0.86, 18, 100), MISS, "sat on", 440, 1160)
    for e in (-1, 1):
        tube(w, [P(250 * e, 470, 690), P(255 * e, 60, 800), P(250 * e, -480, 790), P(250 * e, -800, 720)], [88, 74, 66, 50], MISS, "her legs", 10, 48, lambda u, g: W.BLUE if u > 2.0 else MISS)
        for i in range(4):
            fill(w, P(250 * e, -838, 700 + 44 * i), UP, Z, (84 - 8 * i, 44, 41), MISS, "shoes", 440, 1160)
    G = -872.0
    for i in range(-11, 12):
        for j in range(-11, 12):
            fill(w, P(58 * i, G - 20, 58 * j), UP, X, (53, 15, 53), CHAIR if (i + j) % 2 else BAG, "floor", 600, 1160)
    for k in range(9):                                                       # and nobody is allowed to look
        g = -math.pi / 2 + (k - 4) * 0.40 + (0.2 if k == 4 else 0)
        c = P(620 * math.cos(g), G, 620 * math.sin(g))
        if k == 4:
            continue
        f = -c * P(1, 0, 1)
        man(w, c, UP, f, (BAG, MISS, CHAIR)[k % 3], 1.02, ((0.75, 0.1), (0.75, 0.1)), part="class")
        u = W.unit(f)
        s = np.cross(UP, u)
        for e in (-1, 1):
            fill(w, c + u * 86 + UP * 136 + s * 24 * e, UP - u * 0.7 - s * 0.35 * e, s, (50, 11, 44), CHAIR if k % 3 != 2 else MISS, "books", 440, 1160)
    for m in range(3):                                                       # her tea
        ring(w, P(560, -470 + 34 * m, -230) , UP, 60 + 8 * m, 14, (13, 31), W.BLUE if m == 2 else MISS, "tea")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "books", "lips", "bag", "seam", "tea", "seat", "legs", "skirt", "sat on", "her legs", "shoes", "class", "limb", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-380, 60, -1090], [0, -30, 0], 112),
    "lips": eye([240, 40, -1150], [0, -10, -300], 96),
    "class": eye([-900, -560, -600], [100, -300, 0], 110),
    "miss": eye([960, -120, 560], [0, 120, 60], 108),
}
PARTS = {"nucleus": "Suds", "membrane": "Chairstack", "cytoplasm": ("Movingday", "even"), "sky": "Drifters"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 3), ("Moth", "Space", 3), ("Ladybird", "Mass", 3))]
HIVES = []
