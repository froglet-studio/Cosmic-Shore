"""A garden built up in the air on arches, one floor above another, in a hot flat brown city.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shemissedthehills"
SEED = 4344
NAME = "She Said She Missed the Hills"
DESCRIPTION = "The queen came from somewhere green, and she did not say anything, but he noticed. So he built her a hill. It is made of brick, seven floors of it, each one a bit smaller, and there is lead on every floor and earth on the lead and big trees in the earth, with their roots hanging down through somebody's ceiling. It has not rained since she got here. So there are people inside, going round and round on the handle of a great long screw, and the water goes up from the river and comes down again over every step. She says it is very nice. She says the hills were bigger. Fly up from floor to floor under the hanging leaves, through the arches where it is cool, and over the top to see how flat it is"
ORIGIN = {
    "maker": "a king who noticed",
    "today": "seven floors of brick, and a river a long way down",
    "needs": "rain, just once",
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


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


STEP, IN = 54.0, 33.0


def half(i):
    return 262.0 - IN * i


def rise(d):
    return R + 6


def edge(side, a, r, y):
    """side 0 to 3, a along it, r out from the middle"""
    x, z = ((r, a), (-a, r), (-r, -a), (a, -r))[side]
    return at(x, z, y)


def garden(w):
    for i in range(7):
        b = half(i)
        y0 = 8 + STEP * i
        n = max(3, round(2 * b / 47))
        long = 2 * b / n
        for side in range(4):
            for k in range(n):
                a = -b + long * (k + 0.5)
                p = edge(side, a, b, y0)
                u = W.unit(p)
                o = W.unit(edge(side, a, b + 2, y0) - p)
                o = W.unit(o - u * (o @ u))
                t = np.cross(u, o)
                big = 1 + (y0 + 20) / R
                w.part = "pier"
                for g in (-1, 1):
                    w.plate(p + u * 15 + t * g * (long * big / 2 - 5.5), o, u, (9.5, 13, 29), C)
                w.part = "arch"
                for g in (-1, 0, 1):
                    q = 0.95 * g
                    w.plate(p + u * (27 + 13 * math.cos(q)) + t * math.sin(q) * (long * big / 2 - 7), W.unit(u * math.cos(q) + t * math.sin(q)), W.unit(t * math.cos(q) - u * math.sin(q)), (13, 8, long * big * 0.34), W.BLUE if g == 0 else C)
                w.part = "slab"
                w.plate(p + u * 49 - o * (IN / 2 - 4), u, t, (IN + 10, 7, long * big * 0.96), C)
                w.part = "wall"
                w.plate(p + u * 22 - o * 30, o, t, (40, 6, long * big * 0.92), B)
                s = i * 7 + side * 3 + k                          # and hanging down through somebody's ceiling
                if (3 * s) % 5 < 3:
                    w.part = "leaf"
                    m = 2 + s % 3
                    for h in range(m):
                        w.plate(p + o * (9 + 2 * h) + u * (47 - 16 * h) + t * 4 * math.sin(s), W.unit(o + u * 0.2 * math.cos(h)), W.unit(u + t * 0.1), (19 - 3 * h, 4, 15), A)
                if i == 6 or s % 2:
                    continue
                c = p + u * 53 - o * 9
                w.part = "trunk"
                w.plate(c + u * 13, o, u, (6, 6, 25), B)
                w.part = "leaf"
                if s % 4 == 1:
                    for h in range(6):
                        g = math.tau * h / 6 + s
                        v = o * math.cos(g) + t * math.sin(g)
                        w.plate(c + u * 29 + v * 14, W.unit(u + v * 0.5), v, (9, 4, 26), A)
                else:
                    hoop(w, c + u * 32, u, o, 13, 6, 16, 6, (A,), 0.2)
                    hoop(w, c + u * 45, u, o, 8, 5, 15, 6, (A,), 0.9)
            w.part = "fall"                                       # comes down again over every step
            p = edge(side, 0, b, y0)
            u = W.unit(p)
            o = W.unit(edge(side, 0, b + 2, y0) - p)
            w.plate(p + o * 14 + u * 27, o, u, (25, 5, 50), W.BLUE)
            w.plate(p + o * 2 + u * 55, u, o, (25, 4, 25), W.BLUE)
    d = UP
    c = at(0, 0, 8 + STEP * 7)
    w.part = "pier"
    for k in range(8):
        q = math.tau * k / 8
        w.plate(c + (F * math.cos(q) + S * math.sin(q)) * 46 + UP * 30, F * math.cos(q) + S * math.sin(q), UP, (11, 11, 58), C)
    w.part = "dome"
    for h, (r, t) in enumerate(((54, 0.1), (45, 0.7), (24, 1.5))):
        hoop(w, c + UP * (66 + 18 * h), UP, F, r, 12, 22, 7, (B, W.BLUE), t)
    person(w, c + S * 12, UP, F, A, C, (0.5, 0.5), 0.62)
    person(w, c - S * 16, UP, W.unit(F + S * 0.7), B, C, (0.5, 2.0), 0.66)


def screw(w):
    # round and round on the handle
    for g in (-1, 1):
        a, b = at(610, 150 * g, 14), at(120, 74 * g, 366)
        v = W.unit(b - a)
        long = np.linalg.norm(b - a)
        m = W.unit(UP - v * (UP @ v))
        s = np.cross(v, m)
        n = 78
        for i in range(n):
            q = i * math.tau / 9
            o = m * math.cos(q) + s * math.sin(q)
            w.part = "screw"
            w.plate(a + v * long * (i + 0.5) / n + o * 17, W.unit(v + (s * math.cos(q) - m * math.sin(q)) * 0.3), o, (9, 5, 27), (C, W.BLUE)[i // 9 % 2])
        w.part = "shaft"
        for h in range(8):
            stick(w, a + v * long * h / 8, a + v * long * (h + 1) / 8, 8, 8, B)
        for i in range(9):
            p = a + v * long * (i + 0.7) / 10
            u = W.unit(p)
            x = np.cross(u, turned(u, F)) * g
            w.part = "stage"
            high = np.linalg.norm(p) - R - 8
            w.plate(p + x * 42 - u * 30, u, x, (36, 6, 40), W.BLUE)
            if high > 70:
                w.plate(p + x * 46 - u * (32 + (high - 34) / 2), x, u, (9, 9, high - 38), B)
            person(w, p + x * 44 - u * 27, W.unit(u - x * 0.15), -x, (A, B, W.BLUE)[i % 3], C, (1.6, 1.2) if i % 2 else (1.1, 1.8), 0.48)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0 and (abs(x) < 330 and abs(z) < 330 or x > 0 and abs(z) < 215 and x < 700) or abs(x - 640) < 62 and d @ UP > -0.5

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.01)
        s = np.cross(d, f)
        c = d * (R + 8)
        if k % 5 == 0:
            w.part = "trunk"
            stick(w, c, c + d * 62, 9, 9, B)
            w.part = "leaf"
            for h in range(7):
                q = math.tau * h / 7
                o = f * math.cos(q) + s * math.sin(q)
                w.plate(c + d * 63 + o * 23, W.unit(d + o * 0.5), o, (12, 5, 41), A)
            return
        w.part = "house"                                          # flat, brown and hot
        for j in range(1 + k % 3):
            m = 62 - 13 * j
            y = 24 + 45 * j
            for g in (-1, 1):
                w.plate(c + f * m * 0.55 * g + d * y, f, s, (43, 8, m * 1.2), (C, B, W.BLUE)[k % 3])
                w.plate(c + s * m * 0.55 * g + d * y, s, f, (43, 8, m * 0.9), (C, B, W.BLUE)[k % 3])
            w.plate(c + d * (y + 25), d, f, (m * 1.2, 6, m * 1.2), C if k % 3 else B)
    spread(w, 210, clear, put)


def plain(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ UP > -0.4 and abs(x - 640 - 20 * math.sin(0.01 * z)) < 44:
            return ("river", A, False, 0)
        return ("land", (B, W.BLUE, C)[(i // 2 + 2 * (h // 2)) % 3], (abs(x) > 340 or abs(z) > 340) and (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0 else (C, 0))


def build(w):
    screw(w)
    garden(w)
    city(w)
    plain(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    screw(w)
    garden(w)
    city(w)
    plain(w)
    core(w)
    air.fill(w, "palm", "steps", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="flower")
    land.first(w, "hat", "head", "arm", "man", "screw", "shaft", "stage", "fall", "trunk", "pier", "arch", "leaf", "slab", "wall", "dome", "house", "river", "land", "core", "core")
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
    "whole": look(F * 660 + S * 760 + UP * 860, UP * 600, 104, UP),
    "steps": look(at(330, 250, 210), at(120, 40, 230), 104, UP),
    "screw": look(at(560, 40, 130), at(220, 100, 300), 104, UP),
    "ledge": look(at(-190, 330, 250), at(120, 190, 210), 104, UP),
    "over": look(at(-200, -190, 620), at(130, 60, 330), 104, UP),
    "far": look(-F * 900 - S * 520 + UP * 520, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Kaijuday", "cytoplasm": ("Bailing", "streams"), "sky": "Oasis"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Time", 4), ("Pachycephalosaurus", "Mass", 2), ("Chlamyphorus", "Space", 4), ("Rootvole", "Time", 3), ("Tyrannosaurus", "Charge", 2))]
HIVES = []
