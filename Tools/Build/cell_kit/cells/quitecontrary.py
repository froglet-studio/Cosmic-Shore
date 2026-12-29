"""It is a garden and it has got bells in it and shells, and it is cross.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "quitecontrary"
SEED = 3059
NAME = "How Does It Grow"
DESCRIPTION = "It is a garden, and it is all in rows. And there is a girl, and she has got a watering can, and somebody has said something to her, and she has got her arms folded. And there are silver bells, and they are on stalks, and there are shells all up the edges with their mouths open. And there are the maids, and they are all in a row, and they have got frocks on like upside down tulips. And that is all it says. It asks her how does it grow, and it does not wait. And everybody wants it to be somebody horrible. They say it was a queen, and the bells were for squashing your thumbs. My dad says that there is no reason to think so. Somebody made that up later on, because they liked it. And how does it grow? That is a proper question, that is. I asked the man in the garden shop, and he did not know either! He said, you put it in the dirt. And it is not even made of the dirt. They tried it. There was a man, and he put a little tree in a big pot, and he weighed all of the dirt, and he watered it for five years. And it was a great big tree. And he weighed the dirt again, and it was all still there. So what is it made of? It is made of air. She knows. She is not cross, she is just not telling."
SUBJECT = "Mary Mary quite contrary, silver bells and cockle shells, pretty maids in a row, van Helmont's willow experiment"
ORIGIN = {
    "maker": "air",
    "today": "somebody has said something to her",
    "needs": "nobody to ask how it grows",
}
LEAF, MAID, BELL = W.TEAMS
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
    def bell(c, dn, s, dom):                                                 # and there are silver bells
        dn = W.unit(dn)
        x, y = W.tangent_pair(dn)
        for m, (r, h) in enumerate(((0.28, 0.05), (0.52, 0.28), (0.60, 0.58), (0.70, 0.88), (0.95, 1.12))):
            n = max(6, round(math.tau * r * s / 34))
            for i in range(n):
                g = math.tau * i / n
                o = x * math.cos(g) + y * math.sin(g)
                sl = (1.1, 0.4, 0.2, 0.45, 1.0)[m]
                fill(w, c + dn * h * s + o * r * s, o - dn * sl, dn + o * sl, (math.tau * r * s / n * 0.92, 12, 0.30 * s), W.BLUE if m == 4 else dom, "silver bells", 424, 1172)
        for q in W.fibonacci(9):
            fill(w, c + dn * 1.25 * s + q * 0.15 * s, q, W.tangent_pair(q)[0], (0.16 * s, 9, 0.16 * s), W.BLUE, "silver bells", 424, 1172)
    for k in range(13):                                                      # they are on stalks
        g = math.tau * k / 13 + 0.12
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        if o[2] < -0.93:
            continue
        hi = 430 + 200 * ((k * 0.618) % 1)
        pts = []
        for i in range(24):
            u = i / 23
            y = -720 + (hi + 720) * math.sin(u * 1.95) / 1.0
            r = 660 - 40 * math.sin(math.pi * u) - 230 * max(0, u - 0.62) / 0.38
            q = o * r + UP * y + t * 40 * math.sin(3 * u)
            pts.append(q)
        for a, b in zip(pts, pts[1:]):
            fill(w, (a + b) / 2, o, b - a, (24, 24, np.linalg.norm(b - a) * 0.92), LEAF, "stalks", 424, 1172)
        bell(pts[-1] - UP * 6, -UP - o * 0.1, 150, BELL)
        bell(pts[15] + t * 78 - UP * 10, -UP + t * 0.5, 100, BELL)
        for e in (-1, 1):
            for i in range(7):
                u = i / 6
                q = pts[5] + t * e * (28 + 48 * i) + UP * (150 * u - 210 * u * u) + o * 20 * u
                fill(w, q, UP + o * 0.4 - t * e * (0.5 - u), t * e + UP * (0.5 - 0.9 * u), (20 + 74 * math.sin(math.pi * (0.1 + 0.85 * u)), 12, 46), W.BLUE if i == 6 else LEAF, "leaves", 424, 1172)
    for m in range(9):                                                       # it is all in rows
        rr = 300 + 58 * m
        n = round(math.tau * rr / 56)
        for i in range(n):
            g = math.tau * i / n
            q = P(rr * math.cos(g), -760 - 20 * (m % 2), rr * math.sin(g))
            fill(w, q, UP, P(math.cos(g), 0, math.sin(g)), (math.tau * rr / n * 0.92, 10, 53), W.BLUE if m % 4 == 3 else LEAF, "all in rows", 424, 1172)
    for k in range(18):                                                      # and there are shells all up the edges with their mouths open
        g = math.tau * k / 18
        o = P(math.cos(g), 0, math.sin(g))
        t = P(-o[2], 0, o[0])
        c = o * 835 - UP * 745
        for e in (-1, 1):
            for i in range(-3, 4):
                a = 0.36 * i
                for j in range(3):
                    r = 40 + 42 * j
                    d = t * math.sin(a) + (UP * 0.75 + o * 0.62 * e) * math.cos(a)
                    fill(w, c + o * 10 * e + d * r, np.cross(d, t * math.cos(a) - UP * math.sin(a)), d, (0.36 * r * 0.95 + 4, 11, 38), W.BLUE if j == 2 else (MAID if i % 2 else BELL), "cockle shells", 424, 1172)
    for k in range(9):                                                       # and there are the maids, and they are all in a row
        x = -640 + 160 * k
        z = -math.sqrt(max(0, 700 ** 2 - x * x)) if abs(x) < 700 else 0
        c = P(x, -735, z)
        f = W.unit(P(0.25 * x / 700, 0, -1))
        if abs(k - 4) == 0:
            continue
        for m in range(4):                                                   # they have got frocks on like upside down tulips
            r = 84 - 14 * m
            n = max(7, round(math.tau * r / 38))
            for i in range(n):
                g = math.tau * i / n
                v = P(math.cos(g), 0, math.sin(g))
                fill(w, c + UP * (26 + 40 * m) + v * r, v + UP * 0.35, UP - v * 0.35, (math.tau * r / n * 0.92, 11, 39), W.BLUE if m == 0 else MAID, "pretty maids", 424, 1172)
        man(w, c + UP * 100, UP, f, MAID, 1.25, ((0.25, 1.4), (0.25, 1.4)), 0.2, part="pretty maids")
    c = P(0, -735, -690)                                                     # she has got a watering can
    f = W.unit(P(-0.25, 0, -1))
    man(w, c, UP, f, BELL, 2.3, ((0.3, -0.5), (0.3, -0.5)), 0.45, hat=True, part="she is cross")
    can = c + P(150, 40, -40)
    for m in range(4):
        ring(w, can + UP * 32 * m, UP, 62, 11, (14, 30), LEAF if m != 3 else W.BLUE, "a watering can")
    for i in range(8):
        fill(w, can + P(66 + 21 * i, 22 + 17 * i, 0), Z, P(1, 0.8, 0), (17, 17, 26), W.BLUE, "a watering can", 424, 1172)
    for i in range(8):
        g = math.pi * i / 7
        fill(w, can + P(-20 - 60 * math.sin(g), 60 + 70 * math.cos(g), 0), Z, P(-math.cos(g), -math.sin(g), 0), (14, 14, 26), W.BLUE, "a watering can", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she is cross", "limb", "a watering can", "pretty maids", "silver bells", "stalks", "cockle shells", "leaves", "all in rows")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 40, -1168], [0, -20, 0], 124),
    "maids": eye([-200, -480, -1120], [0, -620, -400], 104),
    "bells": eye([-560, 260, -760], [0, 300, 0], 100),
    "above": eye([200, 1060, -360], [0, -200, 0], 104),
}
PARTS = {"nucleus": "Chinashop", "membrane": "Flowerbed", "cytoplasm": ("Scallop", "even"), "sky": "Glasshouse"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Bee", "Mass", 3), ("Ladybird", "Mass", 3))]
HIVES = []
