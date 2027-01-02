"""It is a mirror and it has been asked.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "whoisit"
SEED = 3098
NAME = "It Only Ever Told the Truth"
DESCRIPTION = "It is on the wall and it can talk. And she asks it every day and it says, you are. And that is all it has got to do. And then one day it said, not any more. And it was a little girl, and she was seven. And so she wanted her heart in a box. And there was a man who had to do it and he got a pig's. And there is a house in the wood and it has got seven of everything, and they do not mind if she stays. And there was an apple, and it was only bad on the one side, so that the queen could have a bite as well. And they put her in a glass box, because she was too pretty to put in the ground. And I think about the mirror. It could have said, you are. It could have said it, and nobody would have had to go in a wood. And my mum says that it is a mirror, it cannot do that. But it can! It is the wrong way round, for a start. And your face in it is only half as big as your face. You can draw round it on the glass and see. And you go right away and it is still half, it is always half. And mum did not believe me and she did it with a lipstick. So it does not tell you what is there. It tells you what you look like from inside it. And she never once asked it anything else."
SUBJECT = "Snow White magic mirror, poisoned apple, glass coffin, seven dwarfs, mirror image half size"
ORIGIN = {
    "maker": "somebody who asked it every day",
    "today": "it said, not any more",
    "needs": "to be asked something else",
}
QUEEN, GOLD, HER = W.TEAMS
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
    N = 64                                                                   # it is a mirror
    for i in range(N):
        a = math.tau * (i + 0.5) / N
        o = W.unit(P(math.cos(a) * 1.18, math.sin(a), 0))
        for m, (rx, ry, th, wd) in enumerate(((478, 520, 30, 42), (524, 572, 52, 46), (572, 624, 34, 42))):
            q = P(rx * math.cos(a), ry * math.sin(a), 0)
            t = W.unit(P(-rx * math.sin(a), ry * math.cos(a), 0))
            fill(w, q, Z, t, (wd, th, math.tau * (rx + ry) / 2 / N * 0.92), GOLD if m == 1 and i % 3 else W.BLUE, "a mirror", 446, 1130)
        if i % 4 == 2:                                                       # and it has got curls on
            q = P(640 * math.cos(a), 694 * math.sin(a), 0)
            for h in range(9):
                b = a + 0.75 * h
                fill(w, q + P(math.cos(b), math.sin(b), 0) * (46 - 4 * h), P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (30, 15, 32 - 2 * h), GOLD if h % 3 else W.BLUE, "a mirror", 446, 1130)
    for i in range(-6, 7):                                                   # and there is somebody in it
        for j in range(-6, 7):
            q = P(74 * i, 80 * j, 470)
            if (q[0] / 520) ** 2 + (q[1] / 560) ** 2 > 1:
                continue
            fill(w, q, Z, UP, (70, 8, 76), W.BLUE if (i + j) % 3 else QUEEN, "the glass", 446, 1130)
    f0 = P(0, 700, -60)
    for i in range(9):
        a = math.pi * (0.1 + 0.8 * i / 8)
        for m in range(4):
            fill(w, f0 + P(math.cos(a) * (50 + 42 * m), math.sin(a) * (40 + 34 * m) - 30, 0), Z, P(math.cos(a), math.sin(a), 0), (34 - 5 * m, 26, 36), (GOLD, W.BLUE, HER, GOLD)[m], "a mirror", 446, 1130)
    c = P(-430, -640, -640)                                                  # and she asks it every day
    f = W.unit(P(0.70, 0, 0.18))
    man(w, c, UP, f, QUEEN, 2.6, ((0.9, 0.85), (0.35, -0.35)), 0.0, part="the queen")
    s = np.cross(UP, f)
    for m in range(8):
        r = 210 - 21 * m
        n = round(math.tau * r / 42)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            v = f * math.cos(g) + s * math.sin(g)
            train = 1 + 0.75 * max(0, -math.cos(g)) * max(0, 1 - m / 4)
            fill(w, c + UP * (10 + 38 * m) + v * r * train, v + UP * 0.5, UP - v * 0.5, (math.tau * r * train / n * 0.9, 12, 42), W.BLUE if m == 0 or i % 7 == 0 else QUEEN, "the queen", 446, 1130)
    hd = c + UP * 2.6 * 184
    for i in range(-6, 7):                                                   # with a collar up
        a = 0.30 * i
        v = -f * math.cos(a) + s * math.sin(a)
        for m in range(4):
            fill(w, hd - UP * 66 + v * (64 + 20 * m) + UP * 38 * m, v - UP * 0.4, UP + v * 0.5, (24 + 6 * m, 11, 38), W.BLUE if m == 3 else HER, "the queen", 446, 1130)
    for i in range(10):
        g = math.tau * i / 10
        v = f * math.cos(g) + s * math.sin(g)
        fill(w, hd + UP * 74 + v * 56, v, UP, (32, 13, 34), GOLD, "the queen", 446, 1130)
        if i % 2 == 0:
            fill(w, hd + UP * 108 + v * 56, v, UP, (17, 13, 34), GOLD, "the queen", 446, 1130)
    ap = P(60, -690, -760)                                                   # and there was an apple, and it was only bad on the one side
    for q in W.fibonacci(110):
        rr = 96 * (1 - 0.18 * max(0, q[1]) ** 6)
        if q @ W.unit(P(-0.75, 0.25, -0.6)) > 0.86:
            continue
        fill(w, ap + q * rr, q, W.tangent_pair(q)[0], (30, 13, 30), HER if q[0] > -0.05 else QUEEN, "an apple", 446, 1130)
    for i in range(3):
        fill(w, ap + UP * (96 + 24 * i) + X * 6 * i * i, X, UP, (14, 14, 23), GOLD, "an apple", 446, 1130)
        fill(w, ap + P(34 + 26 * i, 126 + 8 * i, 0), UP, X, (34 - 9 * abs(i - 1), 11, 25), GOLD, "an apple", 446, 1130)
    g0 = P(480, -560, -560)                                                  # and they put her in a glass box
    lx = W.unit(P(0.86, 0, 0.50))
    lz = np.cross(lx, UP)
    for i in range(-5, 6):
        for h in (-1, 1):
            fill(w, g0 + lx * 50 * i + lz * 112 * h, lz, lx, (13, 13, 48), GOLD, "a glass box", 446, 1130)
            fill(w, g0 + lx * 50 * i + lz * 84 * h + UP * 150, lz, lx, (13, 13, 48), GOLD, "a glass box", 446, 1130)
        for j in range(-2, 3):
            fill(w, g0 + lx * 50 * i + lz * 46 * j - UP * 26, UP, lx, (43, 18, 47), W.BLUE if abs(j) == 2 else QUEEN, "a glass box", 446, 1130)
        if abs(i) == 5:
            for h in (-1, 1):
                for m in range(3):
                    fill(w, g0 + lx * 50 * i + lz * (106 - 9 * m) * h + UP * (26 + 46 * m), lx, UP, (16, 16, 44), GOLD, "a glass box", 446, 1130)
    man(w, g0 - lx * 220 + UP * 30, lx, UP, HER, 1.9, ((0.5, 0.0), (0.5, 0.0)), 0.0, part="a little girl")
    for q in W.fibonacci(40):
        if q @ UP < 0.35:
            fill(w, g0 - lx * 220 + UP * 34 + lx * 1.9 * 186 + q * 62, q, W.tangent_pair(q)[0], (28, 12, 28), QUEEN, "a little girl", 446, 1130)
    for k in range(7):                                                       # and it has got seven of everything
        a = -2.45 + 0.52 * k + (0.25 if k > 3 else 0)
        q = g0 + P(330 * math.cos(a), -90 - 0 * k, 215 * math.sin(a)) if k < 5 else g0 + P(-300 + 130 * (k - 5), -90, 250)
        if np.linalg.norm(q) > 1085:
            q = q * 1085 / np.linalg.norm(q)
        f2 = W.unit(P(g0[0] - q[0], 0, g0[2] - q[2]))
        kk = 0.92
        man(w, q, UP, f2, (HER, QUEEN, GOLD)[k % 3], kk, ((0.6, 0.0), (0.6, 0.0)), 0.0, part="seven of them")
        for m in range(5):
            r = 30 - 5.5 * m
            for i in range(6):
                g = math.tau * i / 6
                v = P(math.cos(g), 0, math.sin(g))
                fill(w, q + UP * (196 * kk + 21 * m) + v * r - f2 * 3 * m * m * 0.5, v, UP, (math.tau * r / 6 * 0.95, 10, 20), (GOLD, HER, QUEEN)[k % 3], "seven of them", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "an apple", "a little girl", "seven of them", "the queen", "limb", "a glass box", "a mirror", "the glass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -60, 0], 124),
    "queen": eye([-240, -60, -1140], [-400, -260, -600], 92),
    "her": eye([360, -200, -1090], [470, -580, -560], 86),
    "back": eye([560, 420, 980], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Barberschair", "membrane": "Impossiblestairs", "cytoplasm": ("Rose", "even"), "sky": "Chapel"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Time", 4), ("Peafowl", "Space", 4), ("Cassida", "Mass", 3), ("Casuarius", "Charge", 2), ("Sturgeon", "Charge", 4))]
HIVES = []
