"""Wooden wheels as tall as a person, stuffed with straw and set on fire, rolling down a dark hill to the river.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stillaliteatthebottom"
SEED = 4303
NAME = "It Is a Good Year if It Gets to the River"
DESCRIPTION = "They are oak, they weigh as much as a horse, and they have been soaking in the river for a week so that only the straw will burn. When it is quite dark they light them at the top and let go. Six of them come down the hill one after another, throwing off fire at every bump, over the hedge and across the road, with the whole town running beside them. If one gets to the bottom and is still burning there will be a good harvest, and nobody asks what happened to the hedge. Fly down the hill beside the first wheel, look through the middle of it between the spokes, and beat it to the water"
ORIGIN = {
    "maker": "people who had a hill, a river, and some straw",
    "today": "six oak wheels and one match",
    "needs": "a hedge that nobody minds about",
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


def ang(d):
    return math.acos(max(-1.0, min(1.0, d @ UP)))


def bent(d):
    a = math.atan2(d @ S, d @ F)
    return ang(d) + 0.06 * math.sin(3 * a + 0.5)


def rise(d):
    q = bent(d)
    return R + 6 + 190 * math.exp(-((max(0.0, q) / 0.86) ** 2.6)) + 22 * smooth(1.86, 2.0, q)


RUNS = [(0.10, 0.80, 2.3), (0.95, 1.05, 1.35), (-0.75, 0.62, 1.35), (1.85, 0.70, 1.3), (-1.70, 1.10, 1.35), (3.0, 0.90, 1.4)]


def wheel(w, a, q, k, n):
    d = spot(a, q)
    f = turned(d, spot(a, q + 0.05) * rise(spot(a, q + 0.05)) - d * rise(d))
    v = W.unit(spot(a, q + 0.04) * rise(spot(a, q + 0.04)) - spot(a, q - 0.04) * rise(spot(a, q - 0.04)))
    s = np.cross(d, f)
    r = 46 * k
    c = d * (rise(d) + r + 10 + 14 * (n % 2))
    w.part = "rim"
    for g in (-1, 1):
        hoop(w, c + s * g * 13 * k, s, d, r, 14, 11 * k, 12 * k, (W.BLUE, B))
    w.part = "spoke"
    for j in range(4):
        g = math.pi * j / 4 + n
        e = d * math.cos(g) + f * math.sin(g)
        for m in (-1, 1):
            w.plate(c + e * m * r * 0.52, s, e, (9 * k, 9 * k, r * 0.76), B)
    w.plate(c, s, d, (19 * k, 38 * k, 19 * k), W.BLUE)
    w.part = "flame"
    for j in range(30):                                           # look through the middle of it
        g = math.tau * j / 30 + 0.1
        e = d * math.cos(g) + f * math.sin(g)
        back = max(0.0, 0.4 - 0.8 * (e @ f)) + 0.25
        u = W.unit(e + (-v + d * 0.7) * back * 1.7)
        long = (24 + 13 * (j % 3) + 26 * back) * k
        w.plate(c + e * (r + 10 * k) + u * long * 0.5 + s * 9 * k * math.sin(2.2 * j), W.unit(np.cross(u, s) + s * 0.3 * math.sin(j)), u, (13 * k, 6, long), C)
    for j in range(9):                                            # at every bump
        e = spot(a + 0.05 * math.sin(2 * j), q - 0.06 * k - 0.055 * (j + 1))
        if ang(e) < 0.13 or e @ UP > 0.995:
            break
        t = turned(e, UP)
        w.part = "trail"
        for m in range(3):
            u = W.unit(e + t * 0.5 * (m - 1) + np.cross(e, t) * math.sin(j + 2 * m) * 0.5)
            w.plate(e * (rise(e) + 14) + np.cross(e, t) * 15 * (m - 1) + u * 9, W.unit(np.cross(u, t)), u, (10, 6, 30 - 1.6 * j), C if m != 1 else B)


def wheels(w):
    for n, (a, q, k) in enumerate(RUNS):
        wheel(w, a, q, k, n)
    for j in range(3):                                            # these ones are next
        d = spot(1.3 + 2.1 * j, 0.10)
        f = turned(d, S * math.cos(j) + F * math.sin(j))
        c = UP * 0 + d * (rise(d) + 46)
        w.part = "rim"
        hoop(w, c, f, d, 40, 12, 26, 11, (W.BLUE, A))
        w.part = "spoke"
        for g in range(3):
            e = d * math.cos(math.pi * g / 3) + np.cross(d, f) * math.sin(math.pi * g / 3)
            w.plate(c, f, e, (8, 8 - g, 66), A)


def runners(w):
    m = 0
    for n, (a, q, k) in enumerate(RUNS):
        for i in range(12):
            g = -1 if i % 2 else 1
            x = q + 0.10 - 0.055 * (i // 2)
            if x < 0.16:
                continue
            m += 1
            d = spot(a + g * (0.13 + 0.03 * k + 0.05 * ((i * 0.618) % 1)) / math.sin(x), x)
            f = turned(d, spot(a, x + 0.3) - d)
            c = d * (rise(d) + 4 + 9 * (i % 3 == 0))
            person(w, c, W.unit(d + f * 0.28), f, (A, W.BLUE, B, A)[m % 4], (W.BLUE, B, A)[m % 3], (2.7, 2.2) if i % 3 else (2.9, 0.6), 0.95 if i % 5 else 0.6)
            if i % 3 == 0:
                w.part = "torch"
                s = np.cross(d, f)
                stick(w, c + d * 98 + s * 24, c + d * 130 + s * 28, 6, 6, B)
                w.plate(c + d * 143 + s * 29, f, d, (13, 11, 27), C)


def hedge(w):
    for i in range(74):                                           # nobody asks
        a = math.tau * i / 74
        if any(abs(math.atan2(math.sin(a - b), math.cos(a - b))) < 0.09 for b, q, k in RUNS):
            continue
        d = spot(a, 1.24)
        t = np.cross(d, turned(d, UP))
        w.part = "hedge"
        for h in range(2):
            w.plate(d * (rise(d) + 16 + 23 * h), W.unit(turned(d, UP) + d * 0.2 * math.sin(3 * i)), t, (24, 22 - 6 * h, 37), A if (i + h) % 4 else W.BLUE)
    for i in range(9):
        a = 0.35 + math.tau * i / 9
        for g in (-1, 1):
            d = spot(a, 1.80 + 0.075 * g)
        d = spot(a, 1.66)
        f = turned(d, spot(a + 0.1, 1.66) - d)
        s = np.cross(d, f)
        c = d * (R + 12)
        w.part = "boat"
        for j in range(3):
            for g in (-1, 1):
                w.plate(c + f * 30 * (j - 1) + s * g * (18 - 6 * abs(j - 1)) + d * 12, W.unit(s * g - d * 0.5), W.unit(f - s * g * 0.25 * (j - 1)), (24, 7, 30), W.BLUE)
        person(w, c + d * 5, d, turned(d, UP), B, C, (2.4, 1.0), 0.9)


def town(w):
    made = []
    k = 0
    for i in range(560):
        d = spot(2.399963 * i, math.acos(1 - 2 * (i + 0.5) / 560))
        q = bent(d)
        a = math.atan2(d @ S, d @ F)
        if q < 0.55 or 1.18 < q < 2.06:
            continue
        if q < 1.2:
            if any(abs(math.atan2(math.sin(a - b), math.cos(a - b))) < 0.42 for b, x, z in RUNS) or any(d @ e > 0.985 for e in made):
                continue
            made.append(d)
            f = turned(d, UP)
            c = d * (rise(d) + 2)
            w.part = "tree"
            stick(w, c, c + d * 46, 12, 12, B)
            hoop(w, c + d * 66, d, f, 27, 7, 44, 9, (A,), 0.25)
            hoop(w, c + d * 102, d, f, 17, 6, 34, 8, (A,), 0.8)
            continue
        if any(d @ e > 0.960 for e in made):
            continue
        made.append(d)
        k += 1
        home(w, d, turned(d, UP), (W.BLUE, B)[k % 2], A if k % 3 else W.BLUE, 1.0, 1 + (k % 3 == 0), C)


def country(w):
    def paint(d, i, h):
        q = bent(d)
        if 1.40 < q < 1.86:
            return ("river", A, False, 0)
        if 1.30 < q <= 1.40:
            return ("road", W.BLUE, False, 0)
        a = math.atan2(d @ S, d @ F)
        if q < 1.32 and any(abs(math.atan2(math.sin(a - b), math.cos(a - b))) * math.sin(max(0.05, min(3.1, q))) < 0.085 + 0.02 * z for b, x, z in RUNS):
            return ("lit", C, False, 0)
        return ("hill" if q < 1.4 else "street", B if (i + h) % 3 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 0.5, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    wheels(w)
    runners(w)
    hedge(w)
    town(w)
    country(w)
    core(w)
    air.fill(w, "wheel", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "torch", "hat", "head", "arm", "man", "spoke", "rim", "flame", "trail", "boat", "hedge", "tree", "window", "house", "roof", "river", "road", "lit", "hill", "street", "core")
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
    "whole": look(F * 960 + S * 420 + UP * 620, UP * 260 + F * 120, 104, UP),
    "first": look(spot(0.42, 1.12) * (R + 300), spot(0.10, 0.76) * (R + 210), 104, UP),
    "spokes": look(spot(0.10, 0.80) * (rise(spot(0.10, 0.80)) + 118) + np.cross(spot(0.10, 0.80), F) * -210, spot(0.10, 0.80) * (rise(spot(0.10, 0.80)) + 112), 104, UP),
    "top": look(UP * (R + 420) - F * 190, spot(0.10, 0.85) * (R + 130), 104, UP),
    "hedge": look(spot(0.75, 1.42) * (R + 120), spot(1.0, 1.02) * (R + 170), 104, UP),
    "far": look(-F * 960 + S * 460 + UP * 420, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Gears", "membrane": "Trojanhorse", "cytoplasm": ("Kindling", "streams"), "sky": "Bonfires"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Matamata", "Charge", 4), ("WaterBug", "Space", 4), ("Triturus", "Mass", 4), ("Caddis", "Time", 4), ("Jacana", "Space", 4))]
HIVES = []
