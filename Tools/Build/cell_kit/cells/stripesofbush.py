"""A dry plain where the bushes have arranged themselves in stripes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stripesofbush"
SEED = 3962
NAME = "It Has Rained Once This Year"
DESCRIPTION = "Stripes of bushes along a gentle slope with bare ground between, each stripe drinking the water that runs off the one above."
ORIGIN = {
    "maker": "one cloud, last March",
    "today": "stripes, like a tiger, and nobody drew them",
    "needs": "another cloud",
}
G0 = 456.0
H = W.frame([0.95, 0.24, 0.20], [-0.25, 0.96, 0.10])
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


BANDS = 17.0


def rise(d):
    return 474 + 13 * math.sin(2.2 * (d @ X) + 1.7 * (d @ Y)) + 5 * math.sin(6 * (d @ Z))


def wave(d):
    """Every bush drinks what the last one spilled. That is all it takes."""
    return BANDS * (d @ Z) + 2.3 * math.sin(3.1 * (d @ X) + 1) + 1.7 * math.sin(4.3 * (d @ Y) + 2 * (d @ X)) + 0.9 * math.sin(8 * (d @ Y))


def bushes(w):
    n = 1500
    for i in range(n):
        d = W.fibonacci(n)[i]
        s = math.sin(wave(d))
        if s < 0.52 or d @ W.unit(X + Z * 0.5) > 0.955:
            continue
        c = d * (rise(d) + 4)
        x, y = W.tangent_pair(d)
        tall = 22 + 21 * (s - 0.52) / 0.48 + 7 * math.sin(5 * i)
        w.part = "stem"
        w.plate(c + d * tall * 0.4, x, d, (6, 6, tall * 0.8), B)
        w.part = "bush"
        for k in range(4):
            o = x * math.cos(math.tau * k / 4 + i) + y * math.sin(math.tau * k / 4 + i)
            w.plate(c + d * tall + o * 12, W.unit(o + d * 0.9), np.cross(d, o), (19, 8, 23), A if s > 0.8 else B)


def cloud(w):
    """This is it."""
    d = W.unit(X + Z * 0.5)
    x, y = W.tangent_pair(d)
    c = d * 830
    for i, (p, q, r, h) in enumerate(((0, 0, 92, 24), (112, 20, 68, 0), (-116, -14, 74, 4), (30, 98, 62, -4), (-26, -104, 66, 2), (184, 50, 42, -12), (-190, -50, 46, -10))):
        m = c + x * p + y * q + d * h
        for v in W.fibonacci(int(r * 0.62)):
            if v @ d < -0.62:
                continue
            w.part = "cloud"
            w.plate(m + v * r, v, W.tangent_pair(v)[0], (r * 0.44, 11, r * 0.44), W.BLUE if v @ d > 0.1 else A)
    for i in range(86):
        a = 2.39996 * i
        r = 17.5 * math.sqrt(i + 0.6)
        p = x * math.cos(a) * r * 1.2 + y * math.sin(a) * r
        for k in range(3):
            w.part = "rain"
            w.plate(d * (560 + 74 * k + 9 * ((i * 7) % 8)) + p, x, W.unit(d + x * 0.14), (5, 5, 36), A if (i + k) % 3 else W.BLUE)
    for i in range(9):                                            # and everybody who could get here
        a = math.tau * i / 9 + 0.2
        o = x * math.cos(a) + y * math.sin(a)
        q = W.unit(d * 470 + o * (72 + 48 * (i % 3)))
        w.part = "people"
        person(w, q * (rise(q) + 5), q, turned(q, -o if i % 2 else x), (C, B, C)[i % 3], B if i % 3 != 1 else C, ((2.8, 2.8), (2.5, 2.9), (1.6, 2.8))[i % 3], 0.92)


def goats(w):
    """They have climbed up to see if it is any better from there."""
    k = 0
    for i, d in enumerate(W.fibonacci(230)):
        s = math.sin(wave(d))
        if s > -0.25 or i % 3 or d @ W.unit(X + Z * 0.5) > 0.93:
            continue
        k += 1
        f = turned(d, X * math.sin(i) + Y * math.cos(2 * i) + Z * 0.4)
        g = np.cross(d, f)
        c = d * (rise(d) + 8)
        hue = C if k % 3 else W.BLUE
        w.part = "goat"
        for m in range(2):
            w.plate(c + d * 29 + f * (12 - 24 * m), d, f, (17, 20, 23), hue)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + d * 9 + f * a * 17 + g * b * 6, g, d, (5, 5, 19), hue)
            w.plate(c + d * 60 + f * 22 + g * a * 5, g, W.unit(d - f * 0.7), (4, 4, 15), A)
        w.plate(c + d * (45 if k % 2 else 22) + f * 31, d, f, (11, 13, 19), hue)


def well(w):
    """It is a hundred and ten metres down, and there is a queue."""
    d = W.unit(-X * 0.75 + Y * 0.66)
    x, y = W.tangent_pair(d)
    c = d * (rise(d) + 5)
    for h in range(3):
        for i in range(9):
            a = math.tau * (i + 0.5 * (h % 2)) / 9
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "well"
            w.plate(c + o * 42 + d * (10 + 17 * h), o, d, (27, 10, 15), C if h % 2 else W.BLUE)
    for s in (-1, 1):
        w.part = "frame"
        bar(w, c + x * s * 60, c + x * s * 9 + d * 142, 4, 10, B)
    w.plate(c + d * 146, y, x, (16, 12, 44), C)
    for k in range(3):
        w.part = "rope"
        w.plate(c + d * (52 + 28 * k), x, d, (4, 4, 25), A)
    for i in range(6):
        q = W.unit(c + y * (98 + 60 * i) + x * 22 * math.sin(1.5 * i))
        w.part = "people"
        person(w, q * (rise(q) + 5), q, turned(q, -y), (A, C, B)[i % 3], C if i % 3 != 1 else A, ((0.4, 2.9), (0.4, 0.4), (2.9, 0.4))[i % 3], 0.9)
        w.part = "jar"
        w.plate(q * (rise(q) + 119), x, q, (24, 24, 27), W.BLUE if i % 2 else A)


def floor(w):
    def paint(d, i, h):
        s = math.sin(wave(d))
        if d @ W.unit(X + Z * 0.5) > 0.965:
            return ("puddle", A, False, 0)
        if s > 0.38:
            return ("soil", B, (i + 2 * h) % 6 == 0, 0)
        return ("dust", C if s < -0.35 else W.BLUE, False, 0)
    ground(w, rise, 40, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cloud(w)
    well(w)
    goats(w)
    bushes(w)
    floor(w)
    core(w)
    air.fill(w, "tree", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cactus")
    land.first(w, "people", "jar", "rope", "frame", "well", "rain", "cloud", "goat", "stem", "bush", "puddle", "soil", "dust", "core")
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
    "whole": look(X * 700 + Z * 720 - Y * 480, X * 250 + Z * 180, 106, Z),
    "rain": look(W.unit(X + Z * 0.5) * 575 - Y * 330 + Z * 60, W.unit(X + Z * 0.5) * 690, 104, W.unit(X + Z * 0.5)),
    "stripes": look(-Y * 780 + X * 160 + Z * 220, -Y * 460, 108, Z),
    "well": look(W.unit(-X * 0.75 + Y * 0.66) * 650 - Z * 330, W.unit(-X * 0.75 + Y * 0.66) * 560, 100, W.unit(-X * 0.75 + Y * 0.66)),
    "goats": look(-X * 610 - Y * 260 + Z * 160, -X * 470 - Y * 330 + Z * 60, 104, -X),
    "far": look(-X * 860 + Y * 480 + Z * 420, Y * 0, 108, Z),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Plains", "cytoplasm": ("Drought", "streams"), "sky": "Sundown"}
FLORA = [
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sagittarius", "Mass", 4), ("Tapejara", "Time", 2), ("Archaeopteryx", "Space", 4), ("Yi", "Charge", 4), ("Colugo", "Mass", 4))]
HIVES = []
