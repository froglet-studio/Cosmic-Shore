"""A line of people going up a mountain of snow one behind another, each with a sack, to look for gold.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fortytimesup"
SEED = 4108
NAME = "You Have to Do That Forty Times"
DESCRIPTION = "In 1898 nobody was let over the pass without a ton of food, so everybody carried it up fifteen hundred steps of ice, one sack at a time, and slid back down on a shovel."
ORIGIN = {
    "maker": "a mountain with one low place in it",
    "today": "a ton of flour each, and beans",
    "needs": "fifteen hundred steps, cut in the ice",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.28], [0.92, 0.02, -0.39])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
F, S = X, Z                                                       # they come up from the F side, and go down on the other
R = 464.0


def hill(d):
    if d @ UP <= 0:
        return R
    x, y = math.atan2(d @ F, d @ UP), abs(d @ S)
    ridge = math.exp(-(x / 0.44) ** 2)
    low = 0.55 + 0.45 * min(1.0, (y / 0.42) ** 1.6)
    end = min(1.0, max(0.0, (1.0 - y) / 0.42))
    rough = 26 * math.sin(9 * y + 5 * x) * math.sin(7 * x) * min(1.0, y * 4)
    return R + (510 * ridge * low + rough * ridge) * end


def trail(t, y=0.0):
    """t is how far round. Nought is the very top."""
    d = W.unit(UP * math.cos(t) + F * math.sin(t) + S * (y + (0.30 * math.sin(2 * (t - 1.3)) if 1.3 < t < 4.4 else 0.0)))
    return d


def spot(t, y=0.0):
    d = trail(t, y)
    c = d * hill(d)
    n = trail(t - 0.012, y)
    v = n * hill(n) - c                                           # which way is up
    u = W.unit(d * 0.5 + UP * 0.5) if t < 1.3 else d
    f = turned(u, v)
    return c, u, f, np.cross(u, f)


def climber(w, t, y, k, K=1.05):
    c, u, f, s = spot(t, y)
    steep = 1.0 if t < 1.0 else 0.4
    v = W.unit(u + f * 0.45 * steep)
    p = c + u * 5
    w.part = "climber"
    for m in (-1, 1):
        w.plate(p + s * m * 9 * K + f * m * 9 + u * (20 + 5 * m) * K, f, u, (14 * K, 14 * K, 40 * K), W.BLUE)
    q = p + u * 40 * K
    w.plate(q + v * 20 * K, turned(v, f), v, (33 * K, 20 * K, 42 * K), C)
    w.plate(q + v * 52 * K + f * 4, turned(v, f), v, (19 * K, 19 * K, 20 * K), W.BLUE)
    w.plate(q + v * 65 * K + f * 4, v, f, (31 * K, 9 * K, 31 * K), (A, B)[k % 2])
    w.part = "sack"
    x = -turned(v, f)
    kind = k % 6
    if kind == 5:                                                 # somebody who is taking a piano, in bits
        w.plate(q + v * 34 * K + x * 26 * K, x, v, (62 * K, 16 * K, 74 * K), B)
    elif kind == 2:
        for j in range(3):
            w.plate(q + v * (16 + 25 * j) * K + x * 25 * K, x, s, (22 * K, 26 * K, 50 * K), (A, W.BLUE, B)[j])
    else:
        w.plate(q + v * 28 * K + x * 26 * K, x, v, (43 * K, 30 * K, 54 * K), (A, B, W.BLUE)[k % 3])


def climb(w):
    for k in range(14):                                           # everybody has to go at the speed of the slowest
        climber(w, 0.085 + 0.086 * k, 0.0, k)
    for k in range(26):
        climber(w, 1.33 + 0.117 * k, 0.0, k + 3)
    for k in range(46):
        c, u, f, s = spot(0.05 + 0.0262 * k)
        w.part = "step"
        w.plate(c + u * 1, u, f, (74, 10, 15), A)
    for y in (0.135, -0.135):                                     # and this is the good bit
        for k in range(26):
            c, u, f, s = spot(0.07 + 0.048 * k, y)
            for m in (-1, 1):
                w.part = "slide"
                w.plate(c + s * m * 17 + u * 7, W.unit(u + s * m * -0.8), f, (23, 8, 29), A)
        for k in range(4):
            c, u, f, s = spot(0.20 + 0.27 * k + (0.1 if y < 0 else 0), y)
            u = W.unit(np.cross(f, s)) if np.cross(f, s) @ u > 0 else -W.unit(np.cross(f, s))
            q = c + u * 12
            w.part = "climber"
            w.plate(q, u, f, (30, 6, 40), C)
            w.plate(q + f * 36, u, f, (7, 7, 34), W.BLUE)
            for m in (-1, 1):
                w.plate(q - f * 32 + s * m * 9 + u * 11, u, f, (11, 11, 38), W.BLUE)
                w.plate(q + s * m * 24 + u * 47, s, W.unit(u + s * m * 0.8), (9, 9, 36), B)
            w.plate(q + u * 24, f, u, (28, 18, 34), B if k % 2 else C)
            w.plate(q + u * 51, f, u, (18, 18, 19), W.BLUE)


def top(w):
    c = UP * hill(UP)
    for m in (-1, 1):                                             # the police, and the scales
        w.part = "police"
        person(w, c + S * m * 66 + UP * 8, UP, F, C, B, (0.5, 1.5) if m > 0 else (2.4, 0.5), 1.0)
    q = c + S * 118 - F * 20 + UP * 6
    w.part = "scales"
    w.plate(q + UP * 45, F, UP, (10, 10, 88), W.BLUE)
    w.plate(q + UP * 88, F, W.unit(S + UP * 0.22), (9, 9, 112), W.BLUE)
    for m in (-1, 1):
        w.plate(q + S * m * 50 + UP * (62 + 11 * m), F, UP, (4, 4, 48), W.BLUE)
        w.plate(q + S * m * 50 + UP * (36 + 11 * m), UP, F, (40, 6, 40), W.BLUE)
        w.plate(q + S * m * 50 + UP * (50 + 11 * m), UP, F, (27, 22, 27), A if m > 0 else B)
    p = c - S * 124 + UP * 4
    for h in range(3):
        w.part = "flag"
        w.plate(p + UP * (30 + 58 * h), F, UP, (9, 9, 56), W.BLUE)
    for i in range(3):
        for h in range(2):
            w.plate(p + UP * (150 + 24 * h) - S * (18 + 27 * i) + F * 5 * math.sin(2 * i), W.unit(F + S * 0.3 * math.cos(2 * i)), S, (22, 5, 25), C if (i + h) % 2 else A)


def goods(w, d, k):
    u = d
    f = turned(d, UP + F * 0.1)
    s = np.cross(u, f)
    c = d * (hill(d) + 1)
    w.part = "goods"
    for i in range(3):
        for j in range(3 - i):
            w.plate(c + s * (j - (2 - i) / 2) * 38 + u * (15 + 27 * i), f, s, (25, 32, 35), (A, W.BLUE, B, C)[(i + 2 * j + k) % 4])


def tent(w, d, k):
    u = d
    f = turned(d, UP + S * 0.1)
    s = np.cross(u, f)
    c = d * (hill(d) - 1)
    col = (W.BLUE, C, W.BLUE, B)[k % 4]
    w.part = "tent"
    for m in (-1, 1):
        for i in range(2):
            w.plate(c + s * m * 23 + f * (i - 0.5) * 50 + u * 31, W.unit(s * m + u * 0.75), f, (74, 6, 48), col)
    w.plate(c - f * 52 + u * 24, f, u, (34, 5, 46), W.BLUE if col is not W.BLUE else B)
    w.plate(c + u * 74 + f * 18, f, u, (10, 10, 34), C if col is not C else A)


def camp(w):
    for k in range(48):
        t = 1.30 + 3.1 * ((k * 0.618) % 1.0)
        y = (0.26 + 0.42 * ((k * 0.377) % 1.0)) * (1 if k % 2 else -1)
        d = trail(t, y)
        if k % 3 == 0:
            goods(w, d, k)
        elif t < 3.2:
            tent(w, d, k)
        else:                                                     # somebody is building a boat. They have never built a boat
            u, f = d, turned(d, S)
            s = np.cross(u, f)
            c = d * (R + 8)
            w.part = "boat"
            for i in range(6):
                x = 26 * (1 - 0.13 * (i - 2.5) ** 2)
                for m in (-1, 1):
                    if (i * 3 + k + m) % 5 == 0:
                        continue
                    w.plate(c + f * (i - 2.5) * 27 + s * m * x + u * 17, W.unit(s * m - u * 0.35), f, (30, 6, 25), B if i % 2 else C)
                w.plate(c + f * (i - 2.5) * 27 + u * 3, u, f, (x * 1.3, 6, 25), W.BLUE)
            person(w, c + s * 62 - u * 7, u, -s, (A, C)[k % 2], B, (1.5, 2.5), 0.70)

    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP) % math.tau
        if 3.9 < t < 5.05:
            return ("lake", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        z = hill(d)
        y = abs(d @ S)
        if z > R + 130 and y > 0.17 and math.sin(9 * y + 11 * t) > -0.1:
            return ("rock", B, (i + h) % 3 == 0, 0)
        return ("snow", W.BLUE, y > 0.2 and (i + 2 * h) % 5 == 0, 0)
    ground(w, lambda d: hill(d) - 4, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    climb(w)
    top(w)
    camp(w)
    core(w)
    air.fill(w, "sledge", "steps", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="flake")
    land.first(w, "police", "scales", "flag", "climber", "sack", "step", "slide", "goods", "boat", "tent", "lake", "rock", "snow", "core")
    room.open_starts(w)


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
    "whole": look(W.unit(UP * 0.95 + F * 0.85 + S * 0.10) * 1150, UP * 560, 104, UP),
    "line": look(spot(1.12, 0.20)[0] + spot(1.18)[1] * 90, spot(0.35)[0] + spot(0.35)[1] * 60, 104, UP),
    "slide": look(spot(0.30, 0.115)[0] + spot(0.30, 0.115)[1] * 85, spot(0.75, 0.115)[0] + spot(0.75, 0.1)[1] * 30, 104, UP),
    "top": look(UP * (hill(UP) + 150) - F * 210 + S * 40, UP * (hill(UP) + 45), 104, UP),
    "side": look(W.unit(UP * 0.75 + F * 0.75 - S * 0.75) * 1000, W.unit(UP + F * 0.5) * 700, 104, UP),
    "far": look(-F * 960 + UP * 480 - S * 300, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Skimountain", "cytoplasm": ("Downhill", "streams"), "sky": "Snowfirs"}
FLORA = [
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Smilodon", "Space", 2), ("Bison", "Time", 2), ("YetiCrab", "Mass", 4), ("Elasmotherium", "Charge", 2), ("MuskOx", "Charge", 2))]
HIVES = []
