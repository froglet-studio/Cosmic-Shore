"""A longship that took a whole winter to build, and a thousand people with torches who have come to set fire to it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "tookthemallwinter"
SEED = 4311
NAME = "It Took Them All Winter to Build"
DESCRIPTION = "It has a dragon on the front with proper teeth, forty shields down each side, and a sail with a raven on it. The joiner and the plumber and the man from the bank made it in a shed, every Tuesday and Thursday since October. Tonight they have dressed up as Vikings and pulled it through the town, and now a thousand of them are walking round it in a ring with torches, singing. When the bugle goes they will all throw them in. Then they will go to eleven different halls and dance until breakfast, and on Thursday they start on the next one. Fly round with the ring of torches, in over the shields, and up the mast before it catches"
ORIGIN = {
    "maker": "the joiner, the plumber, and the man from the bank",
    "today": "planks, forty shields, and every Tuesday and Thursday",
    "needs": "a thousand people who are about to let go",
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


HALF = 300.0


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S, d @ F)
    return R + 8 + 22 * smooth(1.5, 2.1, q) * (1 + math.sin(4 * a + 3 * q))


def flame(w, c, d, k, z):
    for g in range(3):
        o = turned(d, F * math.cos(2.1 * g + k) + S * math.sin(2.1 * g + k))
        v = W.unit(d + o * (0.30 + 0.12 * math.sin(k + g)))
        w.plate(c + v * 19 * z, W.unit(np.cross(v, o)), v, (12 * z, 6, 33 * z), C)


def beam(x):
    return 78 * max(0.0, 1 - (abs(x) / 1.03) ** 2.6)


def ship(w):
    n = 13
    for i in range(n):
        x = -1 + 2 * (i + 0.5) / n
        up = 118 * abs(x) ** 3.2
        for h in range(4):
            wide = beam(x) * (0.45 + 0.19 * h) + 5
            slope = 0.5 - 0.13 * h
            d, f, s = axes(HALF * x, 0)
            for g in (-1, 1):
                w.part = "plank"
                p = at(HALF * x, g * wide, 40 + 24 * h + up)
                t = at(HALF * (x + 0.04), g * (beam(x + 0.04) * (0.45 + 0.19 * h) + 5), 40 + 24 * h + 118 * abs(x + 0.04) ** 3.2) - p
                w.plate(p, W.unit(s * g - d * slope), W.unit(t), (25, 9, 2 * HALF / n * (1 + 0.35 * abs(x) ** 3) * 0.95), B)
        w.part = "keel"
        d, f, s = axes(HALF * x, 0)
        w.plate(at(HALF * x, 0, 24 + up), d, W.unit(f + d * 1.25 * x * abs(x)), (22, 13, 2 * HALF / n * (1 + 0.3 * abs(x) ** 3) * 0.95), B)
    for i in range(20):                                           # forty of these
        x = -0.74 + 1.48 * (i + 0.5) / 20
        d, f, s = axes(HALF * x, 0)
        for g in (-1, 1):
            p = at(HALF * x, g * (beam(x) * 1.02 + 20), 128 + 118 * abs(x) ** 3.2)
            w.part = "shield"
            hue = (C, A)[i % 2]
            w.plate(p, s * g, d, (19, 8, 32), hue)
            w.part = "boss"
            w.plate(p + s * g * 8, s * g, d, (9, 8, 9), W.BLUE)
            if i % 2:                                             # he is only sitting there until they start
                person(w, at(HALF * x, g * (beam(x) * 0.62), 112), d, -s * g, (W.BLUE, C)[i % 4 // 2], A, (1.5, 1.5), 0.66)
    c = at(HALF * 1.02, 0, 150)                                   # with proper teeth
    d, f, s = axes(HALF, 0)
    w.part = "neck"
    pts = [c + d * (150 * math.sin(1.5 * k / 6)) + f * (62 * math.sin(3.0 * k / 6)) for k in range(7)]
    for k in range(6):
        v = pts[k + 1] - pts[k]
        w.plate((pts[k] + pts[k + 1]) / 2, s, W.unit(v), (40 - 3 * k, 26 - 2 * k, float(np.linalg.norm(v)) * 0.96), B)
        w.plate((pts[k] + pts[k + 1]) / 2 - W.unit(np.cross(s, W.unit(v))) * -31, s, W.unit(v + np.cross(s, v) * 0.9), (14, 8, 30), C)
    h = pts[-1] + d * 14
    w.part = "jaw"
    w.plate(h + f * 40 + d * 14, W.unit(d + f * 0.12), f, (38, 17, 92), B)
    w.plate(h + f * 32 - d * 23, W.unit(d + f * 0.5), W.unit(f - d * 0.5), (30, 12, 70), B)
    w.part = "tooth"
    for k in range(5):
        for g in (-1, 1):
            w.plate(h + f * (18 + 15 * k) + s * 15 * g - d * 3, s, d, (8, 6, 15), W.BLUE)
    w.part = "eye"
    for g in (-1, 1):
        w.plate(h + f * 22 + s * 23 * g + d * 20, s, d, (18, 8, 18), C)
        w.plate(h - f * 20 + s * 13 * g + d * 38, s, W.unit(d - f), (12, 7, 42), C)
    d, f, s = axes(-HALF, 0)                                      # and this is the other end of it
    w.part = "neck"
    c = at(-HALF * 1.02, 0, 150)
    pts = [c + d * (30 * k + 5) - f * 60 * math.sin(0.5 * k) + f * (k > 4) * 30 * (k - 4) for k in range(7)]
    for k in range(6):
        v = pts[k + 1] - pts[k]
        w.plate((pts[k] + pts[k + 1]) / 2, s, W.unit(v), (30 - 4 * k, 20 - 2 * k, float(np.linalg.norm(v)) * 0.96), B)


def sail(w):
    d, f, s = axes(-10, 0)
    c = d * R
    w.part = "mast"
    for h in range(9):
        w.plate(c + d * (72 + 48 * h), f, d, (19 - h, 19 - h, 46), W.BLUE)
    w.plate(c + d * 446 + f * 14, d, s, (15, 15, 330), W.BLUE)
    w.part = "sail"
    raven = {(3, 4), (4, 4), (2, 5), (3, 5), (4, 5), (5, 5), (1, 6), (2, 6), (5, 6), (6, 6), (3, 3), (4, 3), (4, 2), (3, 6), (4, 6)}
    for i in range(8):
        for j in range(9):
            x, y = (i - 3.5) * 39, 210 + 26 * j
            b = 46 * math.sin(math.pi * min(1, (j + 1) / 9.5)) * (1 - (abs(x) / 210) ** 2)
            w.plate(c + d * y + s * x + f * (16 + b), W.unit(f + s * x * 0.0018 - d * 0.35 * math.cos(math.pi * (j + 1) / 9.5)), d, (37, 6, 25), A if (i, j) in raven else C if i % 2 else W.BLUE)
    w.part = "rope"
    for g in (-1, 1):
        for y in (-1, 1):
            stick(w, c + d * 470 + s * 8 * g, at(-10 + 190 * y, 70 * g, 140), 5, 5, W.BLUE)


def ring(w):
    n = 0
    for k in range(4):
        long = 2 * math.pi * math.hypot(390 + 62 * k, 215 + 62 * k) / 1.414
        m = int(long / 74)
        for i in range(m):
            a = math.tau * (i + 0.5 * (k % 2)) / m
            x, z = (390 + 62 * k) * math.cos(a), (215 + 62 * k) * math.sin(a)
            d, f, s = axes(x, z)
            n += 1
            go = W.unit(-f * math.sin(a) + s * math.cos(a)) * (1 if k % 2 == 0 else -1)
            c = at(x, z, 0) - d * R + d * (rise(d) + 3)
            person(w, c, d, go, (A, W.BLUE, B, A)[n % 4], W.BLUE, (2.5, 0.5) if n % 9 else (2.5, 2.7), 0.86)
            r = np.cross(d, go)
            p = c + d * 92 + r * 27 + go * 10
            w.part = "torch"
            w.plate(p + d * 8, go, d, (7, 7, 30), W.BLUE)
            w.part = "fire"
            flame(w, p + d * 22, d, n, 0.8)
            if n % 5 == 0:
                w.part = "horned"
                for g in (-1, 1):
                    stick(w, c + d * 87 + r * 7 * g, c + d * 100 + r * 18 * g, 5, 5, B)
    d, f, s = axes(-HALF - 40, 0)                                 # when the bugle goes
    w.part = "spark"
    for i in range(110):
        a = 2.399963 * i
        y = 190 + 470 * ((i * 0.618034) % 1)
        r = 150 + 210 * ((i * 0.7549) % 1)
        d, f, s = axes(r * 1.3 * math.cos(a), r * math.sin(a))
        w.plate(d * (R + y), W.unit(d + f * math.sin(i)), W.unit(s + d * math.cos(i)), (8, 5, 17), C)


def town(w):
    made = []
    k = 0
    for i in range(420):
        d = spot(2.399963 * i, math.acos(0.20 - 1.18 * (i + 0.5) / 420))
        if any(d @ e > 0.958 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        if k % 9 == 0:                                            # one of the eleven halls
            home(w, d, f, C, A, 1.5, 1, C)
        else:
            home(w, d, f, W.BLUE, (A, B)[k % 2], 0.95, 1 + k % 2, C)


def field(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ F, d @ UP) * R / 390
        z = math.asin(max(-1, min(1, d @ S))) * R / 215
        if q < 1.1 and math.hypot(x, z) < 0.86:
            return ("lit", C, False, 0)
        if q < 1.24:
            return ("grass", W.BLUE if (i + h) % 3 else A, False, 0)
        return ("street", (B, C, W.BLUE)[(i + h) % 3], (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ship(w)
    sail(w)
    ring(w)
    town(w)
    field(w)
    core(w)
    air.fill(w, "star", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "head", "arm", "man", "fire", "torch", "horned", "spark", "tooth", "eye", "boss", "shield", "rope", "jaw", "neck", "keel", "plank", "mast", "sail", "window", "house", "roof", "lit", "grass", "street", "core")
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
    "whole": look(S * 900 + F * 360 + UP * 860, UP * 590, 104, UP),
    "dragon": look(at(560, 190, 230), at(330, 0, 300), 104, UP),
    "shields": look(at(250, 250, 150), at(-90, 60, 190), 104, UP),
    "mast": look(at(-190, 20, 200), at(20, 0, 420), 104, F),
    "ring": look(at(-560, -330, 130), at(-150, 60, 210), 104, UP),
    "far": look(-S * 960 - F * 380 + UP * 520, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Sails", "membrane": "Arkworks", "cytoplasm": ("Kindling", "streams"), "sky": "Bonfires"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Time", 2), ("Paradisaea", "Charge", 4), ("PeacockSpider", "Space", 4), ("ViolinBeetle", "Mass", 4), ("FanWorm", "Time", 4))]
HIVES = []
