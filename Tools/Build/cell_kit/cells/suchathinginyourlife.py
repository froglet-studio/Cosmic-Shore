"""It is some mice, and there are three, and they are running after a lady.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "suchathinginyourlife"
SEED = 3065
NAME = "They Were Not Even Looking"
DESCRIPTION = "There are three mice, and they are running, and they have got their noses up. And there is a lady, and she is a farmer's wife, and she has got a very big knife. And everybody thinks that she is chasing them. And that is not what it says! It says they all ran after her. They are after her. And they can not see, so they have got their whiskers out in front, and they go all round like a brush, and they feel the wall and they feel her shoe. A mouse does that anyway, even if it can see. It can tell with its whiskers if you moved the table. And you have to sing it in a circle. My nan does one bit and I do the same bit only later, and my brother does it later than me, and it fits. Nobody has to wait. And then nobody knows how to stop. So it is three mice, and they are all going round after each other, and you can not tell which one was first, and that is why it is them. And I looked, and it is one of the oldest ones that anybody wrote down. It is four hundred years. And she has still not caught one, not really. She has only got the tails."
SUBJECT = "Three Blind Mice, farmer's wife, carving knife, musical round canon, whiskers whisking"
ORIGIN = {
    "maker": "somebody four hundred years ago, and nobody knew how to stop",
    "today": "they are all going round after each other",
    "needs": "you to come in a bit later than me",
}
MICE, WIFE, CHEESE = W.TEAMS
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
    tilt = W.unit(P(0.10, 0.80, -0.60))                                      # they are all going round after each other
    ex = W.unit(np.cross(tilt, Z))
    ez = np.cross(ex, tilt)
    at = lambda g, r, h: (ex * math.cos(g) + ez * math.sin(g)) * r + tilt * h
    way = lambda g: ez * math.cos(g) - ex * math.sin(g)
    for m in range(6):                                                       # it is the floor of the kitchen
        rr = 520 + 78 * m
        n = 3 * round(math.tau * rr / 78 / 3)
        for i in range(n):
            g = math.tau * i / n
            if (i + m) % 2 and m not in (0, 5):
                continue
            for a2, b2 in ((-0.25, -18), (0.25, -18), (-0.25, 18), (0.25, 18)):
                fill(w, at(g + a2 * math.tau / n, rr + b2, -150), tilt, at(g, 1, 0), (math.tau * rr / n * 0.46, 13, 34), CHEESE if m in (0, 5) else W.BLUE, "the kitchen floor", 424, 1172)
    for k in range(3):                                                       # there are three mice, and they are running
        g0 = math.tau * k / 3 - 1.25
        col = MICE
        L = 1.12
        for i in range(17):
            u = (i + 0.5) / 17
            g = g0 + L * (u - 0.5)
            r = 128 * math.sin(math.pi * (0.07 + 0.86 * u)) ** 0.75 * (1 - 0.40 * u ** 2)
            c = at(g, 700, 10 + 20 * math.sin(math.pi * u) + 40 * u * u)
            t = way(g)
            o0 = at(g, 1, 0)
            n = max(7, round(math.tau * r / 40))
            for j in range(n):
                a = math.tau * (j + 0.5 * (i % 2)) / n
                d = o0 * math.cos(a) + tilt * math.sin(a)
                fill(w, c + d * r, d, t, (math.tau * r / n * 0.94, 14, L * 700 / 17 * 0.92), W.BLUE if math.sin(a) < -0.6 else col, "a mouse", 424, 1172)
        gh = g0 + L * 0.52
        for e in (-1, 1):
            ec = at(g0 + L * 0.30, 700 + 78 * e, 165)                        # and they have got their noses up
            for m in range(3):
                rr = 16 + 30 * m
                for i in range(4 + 6 * m):
                    a = math.tau * i / (4 + 6 * m)
                    fill(w, ec + (at(g0, 1, 0) * math.cos(a) + tilt * math.sin(a)) * rr, way(gh) - tilt * 0.1, at(g0, 1, 0) * math.cos(a) + tilt * math.sin(a), (math.tau * rr / (4 + 6 * m) * 0.92, 11, 28), CHEESE if m < 2 else W.BLUE, "their ears", 424, 1172)
            for i in range(3):                                               # and they can not see
                fill(w, at(g0 + L * 0.37, 700 + (30 + 25 * i) * e, 105 - 9 * i), tilt + way(gh) * 0.4, at(g0, 1, 0), (13, 24, 23), W.BLUE, "their eyes", 424, 1172)
            for m in range(4):                                               # so they have got their whiskers out in front
                for i in range(7):
                    fill(w, at(gh, 700 + e * (28 + 30 * i), 50 + (m - 1.5) * 13 * i + 10) + way(gh) * (8 + 20 * i * (1 - 0.12 * i)), tilt, at(g0, 1, 0) * e + way(gh) * (0.6 - 0.14 * i) + tilt * (m - 1.5) * 0.4, (8, 8, 31), W.BLUE, "their whiskers", 424, 1172)
            for kk, uu in enumerate((0.26, -0.28)):
                swing = 0.13 * (1 if (e > 0) == (kk == 0) else -1)
                a0, b0 = at(g0 + L * uu, 700 + 82 * e, -50), at(g0 + L * uu + swing, 700 + 96 * e, -132)
                for i in range(4):
                    fill(w, a0 + (b0 - a0) * (i + 0.5) / 4, at(g0, 1, 0), b0 - a0, (30, 30, 27), W.BLUE if i == 3 else col, "a mouse", 424, 1172)
        for q in W.fibonacci(12):
            fill(w, at(gh, 700, 56) + q * 27, q, W.tangent_pair(q)[0], (24, 10, 24), WIFE, "their noses", 424, 1172)
        for i in range(12):
            u = i / 11
            g = g0 - L * 0.5 - 0.055 * i
            fill(w, at(g, 700 + 44 * math.sin(i * 0.8), -30 + 90 * math.sin(i * 0.55)), at(g, 1, 0), way(g) - at(g0, 1, 0) * 0.7 * math.cos(i * 0.8) - tilt * 0.8 * math.cos(i * 0.55), (24 - 13 * u, 24 - 13 * u, 40), WIFE, "their tails", 424, 1172)
    g = -1.25 + math.tau / 6 + 0.1                                           # and there is a lady, and she is a farmer's wife
    c = P(-650, 60, 420)
    f = W.unit(P(-0.2, 0, -1))
    man(w, c, UP, f, WIFE, 2.7, ((0.6, 1.45), (1.3, 0.7)), 1.0, part="a farmer's wife")
    for m in range(6):
        r = 178 - 21 * m
        n = round(math.tau * r / 42)
        for i in range(n):
            a = math.tau * i / n
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, c + UP * (48 + 42 * m) + v * r, v + UP * 0.45, UP - v * 0.45, (math.tau * r / n * 0.92, 13, 42), W.BLUE if m == 0 or v @ f > 0.75 else WIFE, "a farmer's wife", 424, 1172)
    s = np.cross(UP, f)
    kc = c + s * -120 + UP * 700                                             # and she has got a very big knife
    kd = W.unit(s * -0.35 + UP * 1)
    ks = np.cross(f, kd)
    for i in range(13):
        k2 = 1 if i < 4 else 3
        for j in range(k2):
            fill(w, kc + kd * (31 * i - 90) + ks * (j - (k2 - 1) / 2) * 34 * (1 - 0.05 * max(0, i - 8)), f, kd, (31 if k2 > 1 else 36, 11 if k2 > 1 else 32, 29), CHEESE if k2 == 1 else W.BLUE, "a very big knife", 424, 1172)
    cw = P(560, 420, 330)                                                    # and there was some cheese
    for i in range(9):
        for j in range(5):
            for zz in (-1, 1):
                if j * 9 > i * 5 + 9:
                    continue
                q = cw + P(-190 + 48 * i, -110 + 46 * j, 80 * zz)
                if (i * 5 + j * 7) % 11 == 0:
                    continue
                fill(w, q, Z * zz, UP, (45, 13, 43), CHEESE, "some cheese", 424, 1172)
        for zz in range(-1, 2):
            fill(w, cw + P(-190 + 48 * i, -84 + 26 * i, 52 * zz), P(-0.5, 0.9, 0), X + UP * 0.55, (49, 13, 52), W.BLUE if (i + zz) % 4 == 0 else CHEESE, "some cheese", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "their whiskers", "their noses", "their eyes", "their ears", "a very big knife", "limb", "a farmer's wife", "a mouse", "their tails", "some cheese", "the kitchen floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 200, -1160], [0, 0, 0], 122),
    "faces": eye([-480, 460, -960], [0, 60, -560], 92),
    "her": eye([-300, 620, -560], [-650, 420, 420], 88),
    "above": eye([120, 1090, -300], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Threeofus", "membrane": "Catasleep", "cytoplasm": ("Raceday", "even"), "sky": "Pantry"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TorchLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zebra", "Charge", 2), ("Macaw", "Time", 3), ("Anteater", "Space", 4), ("Shieldbug", "Mass", 4), ("Sloth", "Mass", 2))]
HIVES = []
