"""The morning after a cargo ship lost forty boxes, and the whole of the beach has gone orange.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodyorderedthese"
SEED = 4276
NAME = "Nobody Here Ordered These"
DESCRIPTION = "A ship full of oranges leaned over too far in the night, and they have all come in on the same tide. They are up to the knees on the sand and rolling in every wave, and the whole village is out with wheelbarrows, buckets, prams and skirts. The boxes are lying open along the shore and the ship is out there on its side. Fly in low with the waves over the oranges, along the beach through the people, and into one of the boxes"
ORIGIN = {
    "maker": "a list to one side",
    "today": "forty boxes, and the lids off",
    "needs": "a lot of marmalade",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.28], [0.94, 0.20, 0.30])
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


def tide(d):
    return (d @ S) - 0.05 * math.sin(6 * math.atan2(d @ F, d @ UP)) - 0.02 * math.sin(13 * d @ F)


def wave(d):
    return math.sin(22 * tide(d))


def rise(d):
    y = tide(d)
    if y > 0.12:
        return R + 6 + 17 * wave(d) * min(1.0, (y - 0.1) * 5)
    return R + 8 + 26 * min(1.0, max(0.0, -y - 0.05) * 2.2)


SHIP = W.unit(UP * 0.62 + S * 0.78)


def one(w, p, d, t, r):
    w.plate(p, W.unit(d + t * 0.4), t, (r, r, r), C)


def ship(w):
    d = SHIP
    g = turned(d, F + UP * 0.2)
    u = W.unit(d * 0.62 - np.cross(d, g) * 0.78)
    u = W.unit(u - g * (u @ g))
    if u @ S > d @ S:
        u = W.unit(d * 1.24 - u)
        u = W.unit(u - g * (u @ g))
    s = np.cross(u, g)
    c = d * (R + 40)

    def at(x, z, h):
        return c + g * x + s * z + u * h
    w.part = "bridge"
    for h in range(3):
        for m in (-1, 1):
            w.plate(at(-172 + m * 26, 0, 118 + 32 * h), g, s, (30, 8, 96 - 12 * h), W.BLUE if h % 2 == 0 else A)
            w.plate(at(-172, m * (48 - 6 * h), 118 + 32 * h), s, g, (30, 8, 44), W.BLUE)
    hoop(w, at(-172, 0, 236), u, g, 19, 7, 46, 8, (B, C))
    w.part = "hull"
    n = 12
    for i in range(n):
        x = 40 * (i - 5.5)
        q = min(1.0, (n - 0.4 - i) / 3.4)
        for h in range(4):
            for m in (-1, 1):
                w.plate(at(x, m * (44 + 5 * h) * q, 12 + 26 * h), W.unit(s * m - u * 0.15 + g * (0.6 if q < 1 else 0)), W.unit(g - s * m * (0.6 if q < 1 else 0)), (25, 9, 41), B if h else W.BLUE)
        w.plate(at(x, 0, 0), u, g, (80 * q, 9, 38), W.BLUE)
        w.plate(at(x, 0, 104), u, g, (94 * q, 8, 38), W.BLUE)
    w.part = "box"
    for i in range(5):
        for j in range(3):
            for h in range(2):
                if (i * 3 + j * 5 + h * 7) % 4 == 0:              # those are the ones
                    continue
                w.plate(at(-92 + 56 * i, 33 * (j - 1) - 7 * h, 124 + 31 * h), u, g, (31, 29, 53), (A, C, B)[(i + j + h) % 3])


def boxes(w):
    made = []
    n = 0
    for i in range(26):
        t = math.tau * (i + 0.5) / 26 - 0.12
        if i % 26 == 25:
            continue
        y = 0.06 + 0.10 * math.sin(4 * i)
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.sqrt(1 - y * y) + S * (y + 0.05 * math.sin(6 * t)))
        n += 1
        g = turned(d, F * math.cos(1.7 * n) + S * math.sin(1.7 * n) + UP * 0.3)
        s = np.cross(d, g)
        u = W.unit(d + s * 0.16 * math.sin(n) + g * 0.1)
        g = np.cross(s, u)
        k = 1.9 if i in (0, 13) else 1.0
        c = d * (R + 18)
        hue = (A, B, W.BLUE)[n % 3]
        w.part = "box"
        for m in (-1, 1):
            for j in range(3):
                w.plate(c + (s * m * 38 + u * 36 + g * (44 * j - 44)) * k, s, g, (70 * k, 7 * k, 42 * k), hue)
                w.plate(c + (s * m * 19 + u * 74 + g * (44 * j - 44)) * k, u, g, (36 * k, 7 * k, 42 * k), hue if j % 2 else W.BLUE)
            v = W.unit(g * 0.5 + s * m)
            w.plate(c + (g * 68 + s * m * 38 + v * 20 + u * 36) * k, np.cross(u, v), v, (68 * k, 6 * k, 36 * k), hue)
        w.plate(c + (u * 36 - g * 68) * k, g, s, (70 * k, 7 * k, 70 * k), hue)
        w.part = "orange"
        for r in range(4):
            for j in range(4 - r):
                for e in range(2):
                    one(w, c + (g * (20 + 24 * r + 9 * e) + s * (18 * (j - (3 - r) / 2)) + u * (13 + 18 * e * (r < 3))) * k, d, W.unit(g + s * math.sin(j + r)), 16.5 * k)
        made.append(d)
    return made


def shore(w):
    # up to the knees
    w.part = "orange"
    n = 0
    for i in range(1500):
        t = math.tau * ((i * 0.618034) % 1.0)
        q = ((i * 0.7548777) % 1.0)
        y = 0.15 - 0.27 * q * q + 0.05 * math.sin(6 * t)
        if q > 0.75 and i % 2:
            continue
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.sqrt(1 - y * y) + S * y)
        n += 1
        one(w, d * (rise(d) + 17 + 4 * math.sin(5 * i)), d, turned(d, F * math.sin(i) + S * math.cos(i) + UP * 0.1), 17 + 5 * (i % 3))
    for i in range(260):                                          # and there are more coming
        t = math.tau * ((i * 0.618034 + 0.3) % 1.0)
        y = 0.24 + 0.115 * (i % 5) + 0.05 * math.sin(6 * t)
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.sqrt(max(0.05, 1 - y * y)) + S * y)
        if d @ SHIP > 0.86:
            continue
        one(w, d * (rise(d) + 12), d, turned(d, F * math.sin(i) + S * math.cos(i) + UP * 0.1), 21)


def people(w):
    for i in range(44):
        t = math.tau * (i + 0.5) / 44 + 0.02
        y = -0.03 - 0.055 * (i % 3) + 0.05 * math.sin(6 * t)
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.sqrt(1 - y * y) + S * y)
        f = turned(d, S + 0.6 * math.sin(3 * i) * (F * math.cos(t) - UP * math.sin(t)))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        person(w, c, d, f, (A, B, W.BLUE)[i % 3], (B, W.BLUE, A)[(i // 2) % 3], ((0.7, 0.7), (1.3, 0.4), (2.5, 2.5))[i % 3], 0.95 if i % 5 else 0.66)
        k = i % 4
        if k == 0:
            w.part = "barrow"
            b = c + f * 62
            w.plate(b + d * 28, d, f, (40, 8, 46), A)
            for m in (-1, 1):
                w.plate(b + d * 38 + s * m * 22, W.unit(s * m - d * 0.3), f, (24, 6, 50), A)
                stick(w, b + d * 34 + s * m * 17 - f * 24, b + d * 48 + s * m * 17 - f * 52, 5, 5, W.BLUE)
            w.plate(b + d * 13 + f * 27, s, f, (24, 7, 24), B)
            for j in range(5):
                one(w, b + d * (44 + 11 * (j == 4)) + f * (13 * (j % 2) * 2 - 13) * (j < 4) + s * (18 * (j // 2) - 9) * (j < 4), d, f, 17)
        elif k == 1:
            w.part = "bucket"
            b = c + s * 38 + d * 14
            hoop(w, b, d, f, 12, 6, 24, 5, (B, W.BLUE), -0.15)
            one(w, b + d * 14, d, f, 16)
        elif k == 2:                                              # it was only going to be the one
            for j in range(3):
                one(w, c + d * (112 + 18 * j) + f * 4 * math.sin(j * 2), d, f, 16)


def village(w):
    made = []
    n = 0
    for i in range(330):
        z = 1 - 1.0 * (i + 0.5) / 330
        a = 2.399963 * i
        q = math.sqrt(1 - z * z)
        d = W.unit(-S * z + (F * math.cos(a) + UP * math.sin(a)) * q)
        if tide(d) > -0.30 or any(d @ e > 0.966 for e in made):
            continue
        made.append(d)
        n += 1
        f = turned(d, S)
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        if n % 5 == 0:
            w.part = "pine"
            for h in range(3):
                hoop(w, c + d * (36 + 27 * h), d, f, 30 - 8 * h, 7 - h, 31, 8, (A,), 0.8)
            continue
        hue = W.BLUE if n % 3 else A
        w.part = "house"
        for m in (-1, 1):
            w.plate(c + f * m * 28 + d * 24, f, s, (46, 8, 74), hue)
            w.plate(c + s * m * 38 + d * 24, s, f, (46, 8, 48), hue)
            w.plate(c + f * 33 + s * m * 21 + d * 28, f, d, (13, 6, 18), C)
            w.part = "roof"
            for j in range(2):
                w.plate(c + f * m * (30 - 19 * j) + d * (54 + 15 * j), W.unit(d + f * m * 0.8), s, (24, 8, 88), B)
            w.part = "house"
        w.plate(c + f * 33 + d * 18, f, d, (17, 6, 34), B)
        w.plate(c - s * 24 + d * 88, f, d, (13, 13, 30), W.BLUE)


def beach(w):
    def paint(d, i, h):
        y = tide(d)
        if y > 0.12:
            v = wave(d)
            return ("sea", W.BLUE if v > 0.62 else A if v > -0.6 else B, (i + 2 * h) % 3 == 0 and y > 0.45, 0)
        if y > -0.28:
            return ("sand", W.BLUE, False, 0)
        return ("green", A if (i + 2 * h) % 4 == 0 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    people(w)
    ship(w)
    boxes(w)
    shore(w)
    village(w)
    beach(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="duck")
    land.first(w, "hat", "man", "bucket", "barrow", "orange", "bridge", "box", "hull", "pine", "roof", "house", "sand", "green", "sea", "core")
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
    "whole": look(F * 760 + S * 400 + UP * 880, UP * 380 + S * 60, 104, UP),
    "along": look(run(-0.55, -40, 150), run(0.05, 10, 50), 104, run(-0.3, 0, 0)),
    "waves": look(run(0.25, 330, 120), run(0.45, 0, 40), 104, run(0.3, 200, 0)),
    "ship": look(W.unit(UP - S * 0.12 - F * 0.2) * (R + 210), SHIP * (R + 60), 104, UP),
    "people": look(run(0.9, -110, 190), run(1.3, 0, 40), 104, run(1.0, -50, 0)),
    "far": look(S * 760 - F * 560 + UP * 420, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Segments", "membrane": "Mudflat", "cytoplasm": ("Bathtime", "layers"), "sky": "Mostofhim"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hymenocera", "Time", 4), ("Physalia", "Space", 4), ("Tursiops", "Mass", 2), ("Uca", "Charge", 4), ("Torpedo", "Space", 4))]
HIVES = []
