"""Three goes.
"""
import math

import numpy as np

import land
import world as W

KEY = "everyoneawinner"
SEED = 2389
NAME = "Every One a Winner"
DESCRIPTION = "The core is a fairground stall with a prize on every peg, and you may have any of them you can get a ring over. There is a teapot and a duck and a clock and a bear. The rings are in the air now, a good dozen of them, each as wide as a street, and they come in from three people at the edge who are all leaning over the rope. One ring has gone right round the whole stall, which does not count. Fly through the rings on their way in."
ORIGIN = {
    "maker": "a stall that knows exactly how wide its pegs are",
    "today": "crystals here are won by flying into them, and nobody ever throws anything",
    "needs": "pegs, prizes, and rings a very little too small",
}
G0 = 456.0
H = W.frame([0.22, 0.70, 0.68], [0.92, -0.38, 0.08])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
PEGS = [W.unit(H @ np.array(d)) for d in W.fibonacci(9)]
THROW = [W.unit(H @ np.array(d)) for d in ((0.92, 0.10, 0.36), (-0.52, 0.10, 0.85), (-0.30, 0.55, -0.78))]


def ring(w, c, n, r, hue, thick=17.0, m=40, trim=None):
    """A wooden ring: four faces and all the way round."""
    n = W.unit(n)
    s, f = W.tangent_pair(n)
    for i in range(m):
        a = math.tau * (i + 0.5) / m
        d = s * math.cos(a) + f * math.sin(a)
        t = np.cross(n, d)
        for z in (-1, 1):
            w.plate(c + d * r + n * z * thick * 0.62, W.unit(n * z), t, (thick * 1.1, 7, math.tau * r / m * 0.94), hue)
            w.plate(c + d * (r + z * thick * 0.75), d * z, t, (thick * 0.9, 7, math.tau * (r + z * thick * 0.75) / m * 0.93), trim or hue)


def stall(w):
    """Striped, like the roof of one, with a lip round every peg."""
    w.part = "core"
    m = 28
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(8, 16 * round(math.tau * r / 60 / 16))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            if any(d @ p > 0.975 for p in PEGS):
                continue
            t = Z * math.cos(q) - X * math.sin(q)
            stripe = math.floor(q / math.tau * 16) % 2 == 0
            w.plate(d * (G0 - 14), d, t, (math.pi * G0 / m * 0.93, 9, math.tau * r / n * 0.93), C if stripe else W.BLUE)
            if (3 * i + 5 * j) % 15 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def shell(w, c, u, s, prof, hue, m=9, long=None):
    """A turned thing: (height, radius) rings of plates."""
    f = np.cross(u, s)
    for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
        r, L = (r0 + r1) / 2, math.hypot(h1 - h0, r1 - r0)
        n = max(4, min(14, round(math.tau * r / 24)))
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            d = s * math.cos(a) + f * math.sin(a)
            v = W.unit(u * (h1 - h0) + d * (r1 - r0))
            w.plate(c + u * (h0 + h1) / 2 + d * r, np.cross(np.cross(u, d), v), v, (math.tau * r / n * 0.92, 7, L * 0.93), hue(d, (h0 + h1) / 2) if callable(hue) else hue)


def pegs(w):
    for k, u in enumerate(PEGS):
        s, f = W.tangent_pair(u)
        c = u * (G0 - 8)
        w.part = "peg"
        shell(w, c, u, s, [(0, 94), (13, 92), (14, 74), (15, 34), (60, 32), (112, 30)], lambda d, h: W.BLUE if h > 16 else B)
        w.part = "prize"
        top = c + u * 116
        kind = k % 5
        plain = w.plate
        w.plate = lambda p, n, a, size, team, top=top: plain(top + (p - top) * 1.5, n, a, tuple(x * 1.5 for x in size), team)
        if kind == 0:                                            # a teapot
            shell(w, top, u, s, [(0, 30), (16, 52), (42, 58), (68, 46), (80, 22), (90, 24), (94, 8)], B)
            for i in range(4):
                w.plate(top + s * (62 + 13 * i) + u * (30 + 15 * i), f, W.unit(s + u * 1.1), (20 - 2 * i, 16 - 2 * i, 20), C)
            for i in range(5):
                a = -1.3 + 2.6 * (i + 0.5) / 5
                w.plate(top - s * (54 + 34 * math.cos(a)) + u * (42 + 34 * math.sin(a)), f, -s * -math.sin(a) + u * math.cos(a), (12, 12, 20), C)
        elif kind == 1:                                          # a duck
            shell(w, top, W.unit(u), s, [(0, 26), (12, 50), (34, 56), (52, 40), (60, 12)], A)
            shell(w, top + s * 34 + u * 52, u, s, [(0, 14), (12, 30), (34, 32), (50, 18), (54, 4)], A)
            w.plate(top + s * 76 + u * 80, u, s, (30, 10, 34), C)
            w.plate(top - s * 62 + u * 50, W.unit(u + s * 0.5), W.unit(-s + u * 0.6), (44, 9, 42), A)
            for z in (-1, 1):
                w.plate(top + s * 58 + f * z * 23 + u * 88, W.unit(s + f * z), u, (10, 8, 12), W.BLUE)
        elif kind == 2:                                          # a clock
            for i in range(18):
                a = math.tau * i / 18
                d = f * math.cos(a) + u * math.sin(a)
                w.plate(top + u * 72 + d * 62, d, np.cross(s, d), (46, 9, 20.5), B)
            for z in (-1, 1):
                for i in range(5):
                    h = (i - 2) * 23
                    w.plate(top + u * (72 + h) + s * z * 20, s * z, f, (21, 6, 2 * math.sqrt(56 ** 2 - h * h) * 0.95), W.BLUE)
                w.plate(top + u * 88 + s * z * 27, s, u, (8, 6, 38), C)
                w.plate(top + u * 71 + f * 17 + s * z * 27, s, f, (8, 6, 34), C)
                w.plate(top + u * 4 + f * z * 38, f, u, (40, 14, 18), C)
        elif kind == 3:                                          # a bear
            shell(w, top, u, s, [(0, 30), (18, 50), (48, 48), (68, 28)], C)
            shell(w, top + u * 66, u, s, [(0, 22), (14, 40), (40, 40), (56, 20), (60, 4)], C)
            for z in (-1, 1):
                w.plate(top + u * 122 + f * z * 32, s, u, (26, 13, 26), C)
                w.plate(top + u * 48 + f * z * 58 + s * 18, f, W.unit(s + u * 0.4), (20, 18, 46), C)
                w.plate(top + u * 12 + f * z * 34 + s * 52, f, s, (24, 24, 44), C)
                w.plate(top + u * 104 + s * 41 + f * z * 14, s, u, (9, 7, 10), A)
            w.plate(top + u * 90 + s * 47, s, f, (17, 13, 21), W.BLUE)
        else:                                                    # a jar of something
            shell(w, top, u, s, [(0, 26), (10, 48), (74, 48), (88, 34), (98, 36)], lambda d, h: A if h < 60 else W.BLUE)
            shell(w, top + u * 100, u, s, [(0, 40), (15, 38), (18, 8)], B)
        w.plate = plain


def flight(w):
    """Every ring there is, along the way it was thrown."""
    w.part = "ring"
    for k, d in enumerate(THROW):
        goal = max(PEGS, key=lambda p: p @ d)
        a, b = d * 960, goal * 700
        s, f = W.tangent_pair(d)
        for i in range(4):
            t = (i + 0.35) / 4
            swing = s * (150 - 90 * t) * (1 if i % 2 else -1) * (0.4 + 0.6 * (i % 3)) + f * 120 * math.sin(math.pi * t + k)
            c = a * (1 - t) + b * t + d * 70 * math.sin(math.pi * t) + swing
            u = W.unit(c)
            n = W.unit(u + 0.55 * s * math.sin(2.1 * i + k) + 0.45 * f * math.cos(1.7 * i + 2 * k))
            ring(w, c, n, 104, W.TEAMS[k], 17, 30, W.BLUE if i % 2 else None)
    # the ones that have landed: one over a peg, one leaning, one flat on the stripes
    s, f = W.tangent_pair(PEGS[4])
    ring(w, PEGS[4] * (G0 + 30), PEGS[4], 104, A, 15, 30)
    s, f = W.tangent_pair(PEGS[7])
    ring(w, PEGS[7] * (G0 + 62) + s * 74, W.unit(PEGS[7] + s * -0.75), 104, B, 15, 30)
    w.part = "round"                                             # and this one
    ring(w, Y * 30, W.unit(Y + X * 0.34 + Z * 0.12), 700, A, 30, 110, W.BLUE)


def rope(w):
    for k, d in enumerate(THROW):
        s, f = W.tangent_pair(d)
        g = W.unit(Y - d * (Y @ d))
        s = np.cross(g, d)
        w.part = "floor"
        c = d * 1010 - g * 120
        for i in range(5):
            for j in range(3):
                w.plate(c + s * (i - 2) * 66 + d * (j - 1) * 48, g, s, (45, 9, 62), W.BLUE)
        w.part = "rope"
        for i in range(12):
            x = (i + 0.5) / 12 * 2 - 1
            w.plate(c - d * 84 + s * x * 160 + g * (74 + 16 * x * x), d, W.unit(s + g * x * 0.2), (11, 11, 25), W.TEAMS[k])
        for z in (-1, 1):
            w.plate(c - d * 80 + s * z * 166 + g * 50, d, g, (15, 15, 100), W.TEAMS[(k + 1) % 3])
        w.part = "thrower"                                       # leaning right over it
        person(w, c - d * 26 + g * 6 - s * 30, W.unit(g - d * 0.42), -d, W.TEAMS[k], W.TEAMS[(k + 1) % 3], (1.9, 2.4), 1.9)
        w.part = "ring"
        for i in range(3):                                       # still to throw
            ring(w, c + s * 108 + g * (22 + 30 * i) + d * 10, W.unit(g + s * 0.08 * i), 48, W.TEAMS[(k + i) % 3], 11, 14)


def build(w):
    pegs(w)
    rope(w)
    flight(w)
    stall(w)
    land.first(w, "prize", "thrower", "ring", "round", "peg", "rope", "core", "floor")


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


SHOTS = {
    "whole": look(THROW[0] * 640 + THROW[1] * 760 + Y * 420, (THROW[0] + THROW[1]) * 60, 98),
    "throw": look(THROW[0] * 1090 + Y * 170 + X * 40, PEGS[0] * 0 + THROW[0] * 420, 92),
    "prizes": look(PEGS[3] * 640 + W.tangent_pair(PEGS[3])[0] * 330, PEGS[3] * 640, 88, PEGS[3]),
    "low": look(PEGS[5] * 620 + W.tangent_pair(PEGS[5])[0] * 330 + W.tangent_pair(PEGS[5])[1] * 120, PEGS[5] * 640, 88, PEGS[5]),
    "rope": look(THROW[1] * 760 + Y * 90 + W.tangent_pair(THROW[1])[0] * 180, THROW[1] * 1000 - Y * 60, 86),
    "round": look(X * 880 - Z * 240 - Y * 120, X * 300 + Z * 640, 92),
}
PARTS = {"nucleus": "Balloons", "membrane": "Colosseum", "cytoplasm": ("Fairground", "streams"), "sky": "Bigwheel"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Firefly", "Charge", 6), ("Hare", "Time", 2), ("Beetle", "Mass", 3))]
HIVES = []
