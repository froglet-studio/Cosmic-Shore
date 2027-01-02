"""A hall with eight hundred and fifty pillars in it, and stripes on all the arches, whichever way you look.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "whereweweregoing"
SEED = 4327
NAME = "We Came In by One of These"
DESCRIPTION = "It is only one room. They started it in the year 784, and then it was not big enough, so somebody added a bit at the end, and then his son did, and then his. Now there are eight hundred and fifty pillars, and no two of them quite match, because they came off other buildings. Each holds up one arch and then another arch on top of it, red and white, red and white, like a stick of rock. From anywhere at all it looks the same. A family from Leeds has been going round since eleven. Fly straight down one of the long rows between the pillars, turn left anywhere you like, and look for the door"
ORIGIN = {
    "maker": "somebody in 784, then his son, then his",
    "today": "eight hundred and fifty pillars off other buildings",
    "needs": "one way out, somewhere",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


BAY = 116.0
NX = 9
NZ = 3


def rise(d):
    return R + 6


def inside(d):
    x, z = math.atan2(d @ F, d @ UP) * R, (d @ S)
    return abs(x) < BAY * (NX + 0.6) and abs(z) < 0.66


def hall(w):
    for i in range(-NX, NX + 1):
        for j in range(-NZ, NZ + 1):
            x, z = BAY * i, BAY * j
            if (i, j) in ((0, 0),):
                continue
            d, f, s = axes(x, z)
            k = (5 * i + 3 * j) % 7
            w.part = "pillar"                                     # no two of them quite match
            tall = 126
            for h in range(2):
                hoop(w, at(x, z, 20 + tall / 4 + tall / 2 * h), d, f, 13 + (k == 2) * 2, 8, tall / 2 * 0.95, 6, (B, B, A, B, B, W.BLUE, B)[k:k + 1])
            w.part = "capital"
            w.plate(at(x, z, 152), d, f, (35, 9, 35), W.BLUE)
            w.plate(at(x, z, 13), d, f, (37, 9, 37), W.BLUE)
            w.plate(at(x, z, 186), f, d, (25, 25, 56), W.BLUE)
            if i < NX:                                            # one arch, and then another arch on top of it
                for y0, r, thick, name in ((158, 0.50, 21, "low"), (214, 0.50, 25, "high")):
                    m = 9
                    for q in range(m):
                        a = math.pi * (q + 0.5) / m
                        rad = BAY / 2 * 0.90 if name == "low" else BAY / 2 * 0.88
                        xx = x + BAY / 2 + rad * math.cos(a)
                        y = y0 + (rad * 1.02 if name == "low" else rad) * math.sin(a)
                        e, f2, s2 = axes(xx, z)
                        v = W.unit(f2 * math.cos(a) + e * math.sin(a))
                        w.part = name
                        w.plate(at(xx, z, y), v, s2, (math.pi * rad / m * 0.94 * (1 + 0.12 * math.sin(a)), thick, 21), C if q % 2 == 0 else W.BLUE)


def ceiling(w):
    w.part = "ceiling"
    for i in range(-NX * 2, NX * 2 + 1):
        for j in range(-NZ, NZ):
            x, z = BAY / 2 * i, BAY * (j + 0.5)
            if (3 * i + 5 * j) % 11 == 0:
                continue
            d, f, s = axes(x, z)
            w.plate(at(x, z, 296), d, f, (BAY * 0.93, 9, BAY / 2 * 1.5 * 0.93), A if (i + j) % 2 else W.BLUE)
    w.part = "lamp"
    for i in range(-NX, NX):
        for j in range(-NZ, NZ):
            if (i + 2 * j) % 3:
                continue
            x, z = BAY * (i + 0.5), BAY * (j + 0.5)
            d, f, s = axes(x, z)
            hoop(w, at(x, z, 166), d, f, 18, 6, 10, 8, (C,))
            for h in range(4):
                w.plate(at(x, z, 184 + 29 * h), f, d, (5, 5, 27), W.BLUE)


def niche(w):
    # at the end, all gold
    x = BAY * (NX + 0.62)
    for j in range(-NZ, NZ):
        z = BAY * (j + 0.5)
        d, f, s = axes(x, z)
        w.part = "end"
        for h in range(3):
            w.plate(at(x, z, 48 + 88 * h), f, d, (BAY * 0.94, 11, 84), (B, W.BLUE)[(j + h) % 2])
        for r in range(3):
            for q in range(9):
                a = math.pi * (q + 0.5) / 9
                o = s * math.cos(a) + d * math.sin(a)
                w.part = "gold"
                w.plate(at(x - 16, z, 96) + o * (17 + 14 * r), o, f, (math.pi * (17 + 14 * r) / 9 * 0.9, 11, 9), C if (q + r) % 2 else W.BLUE)


def family(w):
    n = 0
    for i in range(-NX, NX):
        for j in range(-NZ, NZ):
            if (2 * i + 3 * j) % 4:
                continue
            x, z = BAY * (i + 0.5), BAY * (j + 0.5)
            n += 1
            for g in range(1 + n % 3):
                d, f, s = axes(x + 24 * g, z + 30 * math.sin(g + n))
                a = 1.3 * n + 0.6 * g
                person(w, at(x + 24 * g, z + 30 * math.sin(g + n), 11), d, f * math.cos(a) + s * math.sin(a), (A, C, B)[(n + g) % 3], (W.BLUE, A, C)[(n + g) % 3], (2.5, 0.4) if (n + g) % 3 == 0 else (0.4, 1.2), 0.80 if g < 2 else 0.5)
            if n % 4 == 0:                                        # the guide has lost them too
                w.part = "map"
                w.plate(at(x + 6, z, 74), W.unit(axes(x, z)[0] + axes(x, z)[1] * 0.7), axes(x, z)[2], (24, 4, 34), W.BLUE)


def court(w):
    # look for the door
    made = []
    k = 0
    for i in range(700):
        d = spot(2.399963 * i, math.acos(1 - 2 * (i + 0.5) / 700))
        x, z = math.atan2(d @ F, d @ UP) * R, d @ S
        if inside(d) or abs(z) < 0.80 and abs(x) < BAY * (NX + 1.3) or any(d @ e > 0.972 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        w.part = "trunk"
        stick(w, c, c + d * 42, 11, 11, B)
        w.part = "tree"
        hoop(w, c + d * 58, d, f, 31, 9, 30, 8, (A,), -0.3)
        hoop(w, c + d * 86, d, f, 27, 9, 30, 8, (A,), 0.6)
        w.part = "orange"
        for g in range(6):
            a = math.tau * g / 6 + k
            w.plate(c + d * (56 + 24 * (g % 2)) + (f * math.cos(a) + np.cross(d, f) * math.sin(a)) * 42, d, f, (10, 10, 10), C)
    d = -UP
    f = turned(d, F)
    s = np.cross(d, f)
    c = d * (R + 6)
    w.part = "tower"
    for h in range(9):
        r = 58 if h < 5 else 42 if h < 8 else 26
        for g, o in enumerate((f, s, -f, -s)):
            w.plate(c + d * (30 + 58 * h) + o * r, o, d, (r * 1.85, 10, 55), (B, C)[h in (4, 7, 8)])
    w.part = "bell"
    hoop(w, c + d * 552, d, f, 22, 8, 26, 8, (C,), 0.3)


def tiles(w):
    w.part = "slab"
    for i in range(-NX * 2 - 1, NX * 2 + 2):
        for j in range(-NZ - 1, NZ + 1):
            for g in (-1, 1):
                x, z = BAY / 2 * i, BAY * (j + 0.5) + BAY / 4 * g
                d, f, s = axes(x, z)
                w.plate(at(x, z, 4), d, f, (BAY / 2 * 0.95, 8, BAY / 2 * 0.95), B if (i + j) % 2 and abs(j + 0.5) < NZ else W.BLUE)


def earth(w):
    def paint(d, i, h):
        return ("court", W.BLUE if (i + h) % 2 else C, not inside(d) and abs(d @ S) > 0.5 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 44, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hall(w)
    family(w)
    niche(w)
    ceiling(w)
    court(w)
    tiles(w)
    earth(w)
    core(w)
    land.first(w, "hat", "head", "arm", "man", "map", "lamp", "gold", "capital", "low", "high", "pillar", "end", "ceiling", "orange", "tree", "trunk", "bell", "tower", "slab", "court", "core")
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
    "whole": look(-F * 420 + S * 960 + UP * 620, UP * 420, 104, UP),
    "row": look(at(-BAY * 7.0, BAY / 2, 118), at(-BAY * 3, BAY / 2, 100), 104, axes(-BAY * 7.5, 0)[0]),
    "across": look(at(-BAY * 0.5, -BAY * 2.5, 96), at(BAY * 1.2, BAY * 1.5, 170), 104, UP),
    "arches": look(at(BAY * 2.5, BAY * 0.5, 130), at(BAY * 4.4, -BAY * 0.2, 240), 104, axes(BAY * 2.5, 0)[0]),
    "end": look(at(BAY * 7.4, -BAY * 0.5, 100), at(BAY * 9.4, -BAY * 0.5, 120), 104, axes(BAY * 7.4, 0)[0]),
    "far": look(F * 760 - S * 860 + UP * 320, UP * 120, 104, UP),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Arches", "cytoplasm": ("Waiting", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Acherontia", "Time", 4), ("Zeus", "Space", 4), ("Deinopis", "Mass", 4), ("Bathypterois", "Charge", 4), ("Badger", "Space", 4))]
HIVES = []
