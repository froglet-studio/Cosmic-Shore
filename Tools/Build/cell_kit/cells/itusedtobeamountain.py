"""The biggest hole that anybody has ever dug, with a road going round and round down into it, and lorries as big as houses.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itusedtobeamountain"
SEED = 4323
NAME = "It Used to Be a Mountain"
DESCRIPTION = "There was a mountain here. They were after the copper in it, and there is only a very little copper in a mountain, so they took the whole thing away. Then they went on down. It is all steps now, forty of them, each as high as a church, and a lorry with a full load takes an hour to come up. You need a ladder to get into one. At eleven o'clock everybody goes and stands behind something, and a siren goes, and one of the steps falls over. Fly down the road round and round behind a lorry, across the green lake at the very bottom, and straight up past all the steps to the top"
ORIGIN = {
    "maker": "people who were after the copper",
    "today": "one road, going round and round",
    "needs": "a siren at eleven o'clock",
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


TURNS = 9.8
WIDE = 43.0
TALL = 36.0
EDGE = 0.585


def ang(d):
    return math.acos(max(-1.0, min(1.0, d @ UP)))


def rise(d):
    # the hole is flat bottomed, and the rest of the hill is still there round it
    q = ang(d)
    if q < EDGE:
        return R + 4
    a = math.atan2(d @ S, d @ F)
    return R + 24 + 478 * smooth(1.72, 0.74, q) + 16 * math.sin(5 * a + 4 * q) * smooth(0.95, 1.4, q)


def road(u):
    # one turn for every step
    a = math.tau * u
    o = F * math.cos(a) + S * math.sin(a)
    rho = 96 + WIDE * u
    p = UP * (R + 14 + TALL * u) + o * rho
    f = np.cross(o, UP) * -1
    f = f if f @ (S * math.cos(a) - F * math.sin(a)) > 0 else -f
    return p, f, np.cross(UP, f), rho, o


def steps(w):
    u = 0.0
    while u < TURNS:
        p, f, s, rho, o = road(u)
        long = min(50.0, 0.42 * rho + 6)
        w.part = "road"
        w.plate(p, UP, f, (WIDE * 0.90, 11, long * 0.95), W.BLUE)
        w.part = "step"
        if u < TURNS - 0.02:
            w.plate(p + o * WIDE / 2 + UP * TALL / 2, W.unit(UP * 0.12 - o), f, (TALL * 0.90, 12, long * 0.97), (B, C, B, A, B)[int(u + 0.001) % 5])
        u += long / (math.tau * rho)


def lorry(w, u, k, full, down):
    # you need a ladder to get into one
    c, f, s, rho, o = road(u)
    d = UP
    if down:
        f, s = -f, -s
    c = c + d * 6

    def p(a, b, h):
        return c + f * a + s * b + d * h
    z = 0.62
    w.part = "tyre"
    for a in (-26, 26):
        for g in (-1, 1):
            w.plate(p(a, 16 * g, 11), s, d, (21, 11, 21), W.BLUE)
            w.plate(p(a, 22 * g, 11), s, d, (9, 4, 9), C)
    w.part = "bed"
    w.plate(p(-12, 0, 27), W.unit(d - f * 0.12), f, (40, 7, 58), C)
    for g in (-1, 1):
        w.plate(p(-12, 21 * g, 38), s, f, (18, 6, 60), C)
    w.plate(p(27, 0, 53), d, f, (44, 6, 25), C)
    w.part = "cab"
    w.plate(p(31, 0, 30), f, s, (30, 13, 34), C)
    w.plate(p(39, 9, 42), f, s, (12, 6, 15), A)
    if full:
        w.part = "ore"
        for g in range(4):
            w.plate(p(-28 + 12 * g, 7 * (-1) ** g, 44 + 5 * (g in (1, 2))), W.unit(d + s * 0.4 * (-1) ** g), f, (21, 14, 18), A)


def digger(w, u, k):
    c, f, s, rho, o = road(u)
    d = UP
    c = c + d * 6
    w.part = "digger"
    for g in (-1, 1):
        w.plate(c + f * 17 * g + d * 7, d, o, (11, 12, 46), W.BLUE)
    w.plate(c + d * 30, d, f, (34, 28, 34), C)
    a, b, e = c + d * 38 + f * 20, c + d * 92 + f * 58, c + d * 50 + f * 92
    w.plate((a + b) / 2, s if abs(s @ f) < 0.5 else o, W.unit(b - a), (11, 11, float(np.linalg.norm(b - a)) * 0.95), C)
    w.plate((b + e) / 2, o, W.unit(e - b), (9, 9, float(np.linalg.norm(e - b)) * 0.92), C)
    w.plate(e - d * 10, W.unit(f + d * 0.4), o, (24, 15, 27), B)


def traffic(w):
    for i in range(17):
        u = 1.3 + 0.483 * i
        if i in (5, 11):
            digger(w, u, i)
        else:
            lorry(w, u, i, i % 2 == 0, i % 2 == 1)
    for i in range(5):                                            # and one of the steps falls over
        u = 5.42 + 0.030 * i
        c, f, s, rho, o = road(u)
        d, o = UP, -o
        w.part = "blast"
        for k in range(9):
            h = 14 * k + 17 * abs(math.sin(2.1 * i + k))
            w.plate(c + d * (30 + h) + o * (18 + 13 * k + 9 * math.sin(3 * k + i)) + f * 13 * math.sin(k + 2 * i), W.unit(d + o * math.sin(k) + f * math.cos(2 * k + i)), W.unit(f + d * math.sin(3 * k)), (12 + 2.4 * k, 9, 13 + 2.4 * k), C)


def rim(w):
    n = 0
    for i in range(22):                                           # and stands behind something
        a = math.tau * i / 22
        d = spot(a, 0.66)
        f = turned(d, UP)
        c = d * (rise(d) + 3)
        s = np.cross(d, f)
        if i % 2:
            w.part = "wall"
            w.plate(c + f * 22 + d * 26, f, s, (50, 13, 104), B)
        for g in (-1, 0, 1):
            n += 1
            person(w, c + s * 34 * g - f * 12, d, f, (A, W.BLUE, B)[n % 3], C, (2.4, 2.6) if i % 2 else (0.4, 1.6), 0.80)
    for i in range(5):                                            # an hour to come up
        a = math.tau * i / 5 + 0.5
        d = spot(a, 1.24)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        w.part = "crusher"
        for k in range(4):
            o = (f, s, -f, -s)[k]
            for h in range(2):
                w.plate(c + o * (44 - 8 * h) + d * (34 + 64 * h), W.unit(o + d * 0.12), d, (84 - 16 * h, 10, 61), B if h else W.BLUE)
        w.part = "belt"
        for k in range(9):
            q = k / 9
            p = c + d * (128 + 120 * q) + s * (30 + 260 * q)
            w.plate(p, W.unit(d - s * 0.42), W.unit(s + d * 0.42), (22, 7, 33), C)
            if k % 3 == 2:
                e = W.unit(p)
                stick(w, e * (rise(e) + 2), p - d * 7, 9, 9, W.BLUE)
        e = W.unit(c + s * 310)
        w.part = "heap"
        for k in range(6):
            hoop(w, e * (rise(e) + 10 + 24 * k), e, turned(e, UP), 78 - 12.5 * k, 9, 27, 14 - k, (A,), 0.95)


def beyond(w):
    made = []
    k = 0
    for i in range(420):
        d = spot(2.399963 * i, math.acos(-0.10 - 0.88 * (i + 0.5) / 420))
        if any(d @ e > 0.956 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        if k % 3 == 0:
            home(w, d, f, W.BLUE, C, 1.0, 1, C)
        else:
            c = d * (rise(d) + 2)
            s = np.cross(d, f)
            w.part = "cactus"
            stick(w, c, c + d * 96, 19, 19, A)
            for g in (-1, 1):
                stick(w, c + d * (34 + 12 * g), c + d * (34 + 12 * g) + s * 28 * g, 13, 13, A)
                stick(w, c + d * (36 + 12 * g) + s * 28 * g, c + d * (72 + 12 * g) + s * 28 * g, 13, 13, A)


def desert(w):
    def paint(d, i, h):
        q = ang(d)
        if q < EDGE:
            return ("lake", A, False, 0)
        return ("desert", (W.BLUE, C, W.BLUE, B)[(i + h) % 4], (i + 2 * h) % 2 == 0 and q > 1.0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    traffic(w)
    steps(w)
    rim(w)
    beyond(w)
    desert(w)
    core(w)
    air.fill(w, "wheel", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "hat", "head", "arm", "man", "ore", "cab", "tyre", "bed", "digger", "blast", "road", "step", "belt", "wall", "crusher", "heap", "window", "house", "roof", "cactus", "lake", "desert", "core")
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
    "whole": look(F * 420 + S * 260 + UP * 1040, UP * 520, 104, F * -1),
    "down": look(road(9.1)[0] + UP * 110, UP * 520 - road(9.1)[4] * 60, 104, UP),
    "bottom": look(UP * 510 + F * 30, road(6.4)[0], 104, UP),
    "road": look(road(6.05)[0] + UP * 62 - road(6.05)[4] * 8, road(5.93)[0] + UP * 10, 104, UP),
    "rim": look(spot(3.4, 0.80) * 1080, UP * 640, 104, UP),
    "far": look(-F * 960 - S * 420 + UP * 560, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Agate", "membrane": "Trafficjam", "cytoplasm": ("Ash", "layers"), "sky": "Skylights"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Time", 4), ("Kentrosaurus", "Mass", 2), ("Llama", "Charge", 2), ("Dimetrodon", "Space", 2), ("Tiger", "Time", 2))]
HIVES = []
