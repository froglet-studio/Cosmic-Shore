"""White dunes as far as anybody can see, with a lake in every dip of them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "therearefishinit"
SEED = 4191
NAME = "It Is Not Supposed to Have Fish in It"
DESCRIPTION = "It looks as if somebody has washed all the sheets in the world and laid them out to dry. It is a desert. It has got sand, and nothing else, and a man in a hat. And then in January it starts to rain, and it does not stop until June, and there is hard ground under the sand, so the rain has nowhere to go. It lies down between the dunes. Some of it is green and some of it is blue, and it is as warm as a bath. There are hammocks standing in it. There are fish in it too, and nobody put them there, and a turtle, and if you ask the man in the hat where they all go in October he points at the mud. Fly along the top of a dune, where the edge is, tip over the steep side, and skim the water."
ORIGIN = {
    "maker": "sand, and half a year of rain",
    "today": "hard ground under a soft desert",
    "needs": "somebody to ask the turtle",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


LAKE = 24.0                                                      # how high the rain comes up


def dune(d):
    """a long easy side for walking up, and a steep one for falling down"""
    u = math.asin(max(-1.0, min(1.0, d @ F)))
    v = math.atan2(d @ S, d @ UP)
    side = math.cos(u)
    p = 1.9 * u + 0.24 * math.cos(4 * v) * side + 0.05 * math.sin(3 * v + 1.0) + 20.35
    n = math.floor(p)
    x = p - n
    tall = 0.80 + 0.20 * math.cos(4 * v + math.pi * n) * side
    h = 176 * tall * (smooth(0.12, 0.70, x) if x < 0.70 else 1 - (x - 0.70) / 0.30)
    h += 70 * max(0.0, math.cos(2 * v + math.pi * n + 1.9)) ** 4 * side          # a saddle, so that a lake has an end
    return h, x


def rise(d):
    return R - 8 + max(LAKE, dune(d)[0])


def where(p, v):
    """how far along the wind it is, for a place in the row of dunes"""
    lo, hi = -math.pi / 2, math.pi / 2
    for _ in range(20):
        u = (lo + hi) / 2
        q = 1.9 * u + 0.24 * math.cos(4 * v) * math.cos(u) + 0.05 * math.sin(3 * v + 1.0) + 20.35
        lo, hi = (u, hi) if q < p else (lo, u)
    return u


def spotted(p, v):
    u = where(p, v)
    d = F * math.sin(u) + (UP * math.cos(v) + S * math.sin(v)) * math.cos(u)
    return u, d, dune(d)[0]


def sand(w):
    """laid along the dunes, a course at a time, the way that the wind did it"""
    cuts = (0.0, 0.10, 0.22, 0.34, 0.46, 0.58, 0.695, 0.80, 0.90, 0.999)
    for n in range(16, 25):
        for j in range(len(cuts) - 1):
            pa, pb = n + cuts[j], n + cuts[j + 1]
            um = where((pa + pb) / 2, 0.0)
            if abs(um) > 1.40:
                continue
            k = max(6, round(math.tau * math.cos(um) * 580 / 62))
            for i in range(k):
                v = math.tau * (i + 0.5 * (j % 2)) / k
                e = math.pi / k
                u, d, z = spotted((pa + pb) / 2, v)
                if abs(u) > 1.38:
                    continue
                q = [spotted(p, y) for p, y in ((pa, v), (pb, v), ((pa + pb) / 2, v - e), ((pa + pb) / 2, v + e))]
                g = [x[1] * (R - 8 + max(LAKE, x[2])) for x in q]
                across, along = g[1] - g[0], g[3] - g[2]
                o = W.unit(np.cross(across, along))
                if o @ d < 0:
                    o = -o
                w.part = "lake" if z < LAKE else ("steep" if j > 5 else "sand")
                t = (A if z > 12 else B) if z < LAKE else (C if j > 5 else W.BLUE)
                w.plate((g[0] + g[1]) / 2, o, W.unit(along - o * (along @ o)), (np.linalg.norm(across) * 0.95, 12, np.linalg.norm(along) * 0.95), t)
                if j in (2, 3, 4) and z > 40 and i % 3 == 0:
                    w.sow((g[0] + g[1]) / 2 + d * 9, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])
    for m in (-1, 1):                                             # the two ends
        for h in range(3):
            w.part = "sand"
            hoop(w, F * m * (R - 4 - 9 * h * h), F * m, UP, 88 - 34 * h, 9 - 3 * h, 32, 12, (W.BLUE, B), 40.0, 0.5 * (h % 2))


def crest(w):
    """the edge, that you could cut paper on"""
    for n in range(-5, 6):
        last = None
        for j in range(150):
            v = -math.pi + math.tau * j / 150
            lo, hi = -1.45, 1.45
            t = n + 20 + 0.70
            for _ in range(22):
                u = (lo + hi) / 2
                p = 1.9 * u + 0.24 * math.cos(4 * v) * math.cos(u) + 0.05 * math.sin(3 * v + 1.0) + 20.35
                lo, hi = (u, hi) if p < t else (lo, u)
            if abs(u) > 1.2:
                last = None
                continue
            d = F * math.sin(u) + (UP * math.cos(v) + S * math.sin(v)) * math.cos(u)
            z = dune(d)[0]
            q = d * (R + 5 + z)
            if last is not None and np.linalg.norm(q - last) < 30:
                continue
            if last is not None and np.linalg.norm(q - last) < 75 and z > 60:
                f = W.unit(q - last)
                m = W.unit((q + last) / 2)
                s = np.cross(m, f)
                w.part = "crest"
                w.plate((q + last) / 2 + m * 7, W.unit(m + s * 0.5 * np.sign(s @ F)), f, (19, 9, np.linalg.norm(q - last) * 0.96), W.BLUE)
            last = q


def lakes():
    """where the deep water is"""
    got = []
    for k in range(5000):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if dune(d)[0] < 6 and all(d @ q < math.cos(0.34) for q in got):
            got.append(d)
    return got


def fish(w):
    for n, d in enumerate(lakes()):
        f = turned(d, S if abs(d @ S) < 0.8 else F)
        s = np.cross(d, f)
        c = d * (R - 8 + LAKE)
        if n % 3 == 0:                                            # one jumps
            for j in range(3):
                g = 0.55 + 1.0 * j
                e = c + s * (j - 1) * 24 + d * (12 + 44 * math.sin(g)) - f * 46 * math.cos(g)
                v = W.unit(d * math.cos(g) + f * math.sin(g))
                o = np.cross(s, v)
                w.part = "fish"
                w.plate(e, s, v, (22, 9, 36), C)
                w.plate(e - v * 27, s, v, (17, 5, 14), B)
                w.plate(e + v * 23, s, v, (13, 8, 9), W.BLUE)
        elif n % 3 == 1:                                          # a hammock, on two poles, in the water
            for m in (-1, 1):
                w.part = "pole"
                w.plate(c + f * m * 74 + d * 44, f, d, (9, 9, 90), B)
            for j in range(5):
                x = (j - 2) * 27
                w.part = "hammock"
                w.plate(c + f * x + d * (18 + 0.006 * x * x), W.unit(d - f * 0.012 * x), f, (42, 5, 26), C if j % 2 else W.BLUE)
            for m in (-1, 1):
                w.part = "pole"
                stick(w, c + f * m * 66 + d * 53, c + f * m * 74 + d * 78, 5, 5, W.BLUE)
            w.part = "sleeper"
            w.plate(c + d * 34, d, f, (24, 14, 44), A)
            w.plate(c + d * 38 + f * 34, d, f, (17, 16, 18), W.BLUE)
            w.plate(c + d * 50 + f * 32, W.unit(d + f * 0.4), f, (32, 5, 30), C)
            for m in (-1, 1):
                w.plate(c + d * 36 - f * 35 + s * m * 8, d, f, (10, 10, 23), W.BLUE)
        else:                                                     # the turtle
            q = c + d * 9
            w.part = "turtle"
            hoop(w, q + d * 5, d, f, 29, 8, 21, 9, (B,), 1.1)
            w.plate(q + d * 17, d, f, (34, 8, 34), B)
            w.plate(q + f * 54 + d * 6, d, f, (17, 14, 24), A)
            for m in (-1, 1):
                w.plate(q + f * 28 + s * m * 46, d, W.unit(s * m + f * 0.6), (15, 6, 36), A)
                w.plate(q - f * 32 + s * m * 36, d, W.unit(s * m - f * 0.7), (12, 6, 24), A)


def huts(w):
    n = 0
    for k in range(900):
        z = 1 - 2 * ((k * 0.7549 + 0.3) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        h, x = dune(d)
        if not (45 < h < 78 and 0.25 < x < 0.5) or any(d @ q > math.cos(0.42) for q in AT):
            continue
        AT.append(d)
        n += 1
        f = turned(d, -F)
        s = np.cross(d, f)
        c = d * (R - 8 + h)
        if n % 2:                                                 # a roof made of leaves
            for i in (-1, 1):
                for j in (-1, 1):
                    w.part = "pole"
                    w.plate(c + f * i * 38 + s * j * 38 + d * 34, f, d, (9, 9, 82), B)
            for h2 in range(3):
                w.part = "leaf"
                hoop(w, c + d * (86 + 24 * h2), d, f, 58 - 21 * h2, 8 - h2, 34, 7, (A, W.BLUE) if h2 % 2 else (A,), 1.1, 0.5 * (h2 % 2))
            person(w, c + d * 4, d, f, C, W.BLUE, (0.6, 2.4), 0.62)
        else:                                                     # palms
            for m in range(3):
                e = c + s * (m - 1) * 52 + f * 20 * (m % 2)
                g = W.unit(d + s * 0.22 * (m - 1))
                for h2 in range(4):
                    w.part = "trunk"
                    w.plate(e + g * (18 + 33 * h2), f, g, (13, 13, 31), B)
                for j in range(6):
                    t = math.tau * j / 6 + m
                    o = f * math.cos(t) + s * math.sin(t)
                    w.part = "leaf"
                    w.plate(e + g * 143 + o * 26, W.unit(d + o * 0.35), o, (17, 5, 40), A)
                    w.plate(e + g * 131 + o * 59, W.unit(d + o * 1.4), W.unit(o - d * 0.8), (13, 5, 32), A)
    for k in range(7):                                            # up along the edge, in a line, with no shoes on
        v = 0.30 + 0.05 * k
        lo, hi = -0.6, 0.6
        for _ in range(20):
            u = (lo + hi) / 2
            p = 1.9 * u + 0.24 * math.cos(4 * v) * math.cos(u) + 0.05 * math.sin(3 * v + 1.0) + 20.35
            lo, hi = (u, hi) if p < 20.70 else (lo, u)
        d = F * math.sin(u) + (UP * math.cos(v) + S * math.sin(v)) * math.cos(u)
        person(w, d * (R - 2 + dune(d)[0]), d, turned(d, S), (C, A, B)[k % 3], C, ((0.4, 0.4), (2.4, 0.6))[k % 2], 0.5)


def country(w):
    AT.clear()
    huts(w)


AT = []
LOOKED = [UP * 480]


def beside(k):
    """low over a lake, along it"""
    q = sorted(lakes(), key=lambda e: -(e @ UP))[k]
    f = turned(q, S if abs(q @ S) < 0.8 else UP)
    LOOKED[0] = q * (R + 40)
    return q * (R + 74) - f * 150


def top(v, more=0.0):
    """a place just over the edge of a dune, v round"""
    lo, hi = -0.6, 0.6
    for _ in range(20):
        u = (lo + hi) / 2
        p = 1.9 * u + 0.24 * math.cos(4 * v) * math.cos(u) + 0.05 * math.sin(3 * v + 1.0) + 20.35
        lo, hi = (u, hi) if p < 20.70 else (lo, u)
    d = F * math.sin(u) + (UP * math.cos(v) + S * math.sin(v)) * math.cos(u)
    return d * (R + dune(d)[0] + more)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    country(w)
    fish(w)
    crest(w)
    sand(w)
    core(w)
    air.fill(w, "fish", "shoal", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="cactus")
    land.first(w, "sleeper", "fish", "turtle", "hammock", "pole", "man", "trunk", "leaf", "crest", "steep", "sand", "lake", "core")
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
    "whole": look(F * 620 + S * 560 + UP * 880, UP * 420, 104, UP),
    "crest": look(top(-0.55, 70), top(-0.1, 20), 104, UP),
    "walkers": look(top(0.66, 60), top(0.40, 20), 104, UP),
    "water": look(beside(1), LOOKED[0], 104, UP),
    "low": look(spot(1.5, 0.75) * 600, spot(1.6, 0.25) * 540, 104, UP),
    "far": look(-F * 960 + S * 320 + UP * 420, UP * 120, 104, UP),
}
PARTS = {"nucleus": "Koi", "membrane": "Insidepyramid", "cytoplasm": ("Reef", "streams"), "sky": "Oasis"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Watusi", "Space", 2), ("Armadillo", "Mass", 4), ("Albatross", "Mass", 1), ("Monitor", "Time", 4), ("Ceratotherium", "Charge", 2))]
HIVES = []
