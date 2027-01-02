"""A market where everything is sold in heaps as tall as you are, and every heap comes to a perfect point.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "doyouwantabag"
SEED = 4331
NAME = "How Does He Get It to a Point"
DESCRIPTION = "Red, yellow, orange, and a blue that makes your teeth hurt. It is all powder. He sits in the middle of it with a very small spoon. He will not say how he gets the top so sharp, and he does it again every time somebody buys some, and he will not start until you have looked away. You must not run in here. You must not sneeze. There is a cat asleep on the turmeric and she has been yellow since March. Overhead there are mats, with the sun coming through the gaps in stripes. Fly low down the lane between the points, under the mats, and round the biggest heap of all to look at the top of it"
ORIGIN = {
    "maker": "a man with a very small spoon",
    "today": "peppercorns, roots, bark, and one flower at a time",
    "needs": "everybody to stop breathing for a second",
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


BIG = (505.0, 0.0)


def rise(d):
    return R + 6


def heap(w, c, u, f, r, high, hue, rows):
    # to a perfect point
    tilt = r / high
    slant = math.hypot(r, high) / rows
    for h in range(rows):
        q = 1 - (h + 0.5) / rows
        n = max(5, round(math.tau * r * q / 25))
        w.part = "heap"
        hoop(w, c + u * high * (h + 0.5) / rows, u, f, r * q, n, slant * 0.95, 7, (hue,), tilt, 0.5 * (h % 2))
    w.part = "point"
    w.plate(c + u * (high + 3), f, u, (6, 6, 17), hue)


def pan(w, c, u, f, r, hue):
    w.part = "pan"
    hoop(w, c, u, f, r, max(8, round(r / 4.6)), 19, 6, (hue, W.BLUE), -0.25)


HUES = (C, B, A, C, A, B)


def lane(w):
    k = 0
    for row, z in enumerate((-226, -98, 98, 226)):
        for i in range(11):
            x = -640 + 108 * i + (54 if row in (0, 3) else 0)
            if math.hypot(x - BIG[0], z - BIG[1]) < 205 or x > 640:
                continue
            k += 1
            d, f, s = axes(x, z)
            r = 45 + 4 * math.sin(3 * k)
            hue = HUES[(i + 2 * row) % 6]
            pan(w, at(x, z, 17), d, f, r + 4, W.BLUE)
            if (row, i) == (2, 5):                                # and who is asleep on the turmeric
                heap(w, at(x, z, 22), d, f, r, 52, C, 3)
                c = at(x, z, 76)
                w.part = "cat"
                for j in range(9):
                    q = 0.3 + 5.0 * j / 8
                    w.plate(c + (f * math.cos(q) + s * math.sin(q)) * 24 + d * 6, d, W.unit(s * math.cos(q) - f * math.sin(q)), (21, 18, 15), A)
                e = c + f * 14 - s * 4 + d * 17
                w.plate(e, d, f, (21, 18, 20), A)
                for g in (-1, 1):
                    w.plate(e + d * 15 + s * 7 * g, f, d, (8, 4, 12), A)
                continue
            heap(w, at(x, z, 22), d, f, r, 122 + 14 * math.sin(2 * k), hue, 7)
    d, f, s = axes(*BIG)
    pan(w, at(*BIG, 20), d, f, 128, C)
    heap(w, at(*BIG, 26), d, f, 122, 330, B, 15)


def mats(w):
    for i in range(14):                                           # with the sun coming through in stripes
        x = -640 + 66 * i
        if i % 5 == 4:
            continue
        for j in range(8):
            z = -154 + 44 * j
            d, f, s = axes(x, z)
            y = 282 - 30 * math.cos(math.pi * z / 176) + 6 * math.sin(3 * i + j)
            w.part = "mat"
            w.plate(at(x, z, y), W.unit(d - s * 0.34 * math.sin(math.pi * z / 176)), s, (47, 5, 42 * 1.5 * 0.92), (W.BLUE, W.BLUE, A, W.BLUE, B)[(2 * i + j) % 5])
    for i in range(8):
        for g in (-1, 1):
            x = -660 + 132 * i
            w.part = "pole"
            for h in range(3):
                stick(w, at(x, g * 162, 8 + 90 * h), at(x, g * 162, 96 + 90 * h), 8, 8, C)
            if i < 7:
                stick(w, at(x + 6, g * 162, 282), at(x + 126, g * 162, 282), 7, 7, C)


def people(w):
    n = 0
    for i in range(10):                                           # with a very small spoon
        x = -586 + 108 * i
        for g in (-1, 1):
            if (i + (g > 0)) % 2 or math.hypot(x - BIG[0], g * 98) < 190:
                continue
            n += 1
            d, f, s = axes(x, g * 128)
            c = at(x, g * 128, 8)
            person(w, c, d, W.unit(-s * g + f * 0.4), (A, B, W.BLUE)[n % 3], (C, A)[n % 2], (1.5, 0.7), 0.66)
            w.part = "spoon"
            m = c - s * g * 34 + d * 44
            w.plate(m, d, s, (4, 4, 20), W.BLUE)
            w.plate(m - s * g * 13, d, s, (9, 4, 10), C)
    for i in range(34):
        x = -650 + 30 * i
        z = 30 * math.sin(2.1 * i) + 8 * math.cos(5 * i)
        if math.hypot(x - BIG[0], z) < 165:
            continue
        d, f, s = axes(x, z)
        v = W.unit(f * (1 if i % 2 else -1) + s * 0.7 * math.sin(i))
        person(w, at(x, z, 8), d, v, (B, W.BLUE, A, W.BLUE, C)[i % 5], (A, C, B)[i % 3], (0.4, 1.3), 0.58)
        if i % 3 == 0:                                            # wants a bag
            w.part = "bag"
            hoop(w, at(x, z, 8) + d * 28 + np.cross(d, v) * 24, d, f, 9, 5, 19, 5, (C, W.BLUE)[i % 2:i % 2 + 1])
    for j in range(9):                                            # who are looking at the top of it
        q = math.tau * j / 9 + 0.2
        x, z = BIG[0] + 172 * math.cos(q), BIG[1] + 172 * math.sin(q)
        d, f, s = axes(x, z)
        v = W.unit(-f * math.cos(q) - s * math.sin(q))
        person(w, at(x, z, 8), W.unit(d - v * 0.16), v, (A, C, W.BLUE)[j % 3], (C, A, A)[j % 3], (2.3, 0.4) if j % 2 else (0.5, 0.5), 0.66)


def town(w):
    def clear(d, x, z):
        return d @ UP > -0.25 and abs(z) < 330 and abs(x) < 760

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.01)
        if k % 4 == 0:
            c = d * (R + 10)
            pan(w, c + d * 6, d, f, 34, C)
            heap(w, c + d * 10, d, f, 31, 82, HUES[(k // 4) % 6], 5)
        else:
            home(w, d, f, W.BLUE, (B, A, W.BLUE)[k % 3], 0.95, 1 + k % 2, C)
    spread(w, 128, clear, put)


def floor(w):
    def paint(d, i, h):
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if d @ UP > 0.0 and abs(z) < 300:
            return ("land", W.BLUE, False, 0)
        return ("land", (B, C, B, C, A)[(i // 2 + h // 2) % 5] if (i // 2 + 2 * (h // 2)) % 3 == 0 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    lane(w)
    mats(w)
    people(w)
    town(w)
    floor(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lane(w)
    mats(w)
    people(w)
    town(w)
    floor(w)
    core(w)
    air.fill(w, "parcel", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "hat", "head", "arm", "man", "spoon", "cat", "point", "bag", "heap", "pan", "mat", "pole", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 900 + S * 560 + UP * 760, UP * 520 + F * 240, 104, UP),
    "lane": look(at(-560, 0, 92), at(-200, 0, 100), 104, UP),
    "points": look(at(-300, -160, 190), at(40, 40, 60), 104, UP),
    "big": look(at(180, 60, 150), at(505, 0, 190), 104, UP),
    "top": look(at(400, -170, 420), at(505, 0, 330), 104, UP),
    "far": look(-F * 420 - S * 1000 + UP * 620, UP * 460, 104, UP),
}
PARTS = {"nucleus": "Baskets", "membrane": "Wicker", "cytoplasm": ("Spice", "layers"), "sky": "Domes"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Boojum", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Monitor", "Mass", 4), ("Upupa", "Space", 4), ("Bactrianus", "Time", 2), ("Litocranius", "Charge", 4), ("Phrynosoma", "Mass", 4))]
HIVES = []
