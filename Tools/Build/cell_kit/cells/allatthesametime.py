"""A long wooden warship with a hundred and seventy oars in three rows, and a man with a flute.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "allatthesametime"
SEED = 4227
NAME = "If One of You Sneezes"
DESCRIPTION = "A long wooden warship with a hundred and seventy oars in three rows, and a man with a flute. They all have to go in together and they all have to come out together. The ones on the bottom row can only see the back of the person in front. There is an eye painted on each side at the front, so that it knows where it is going, and a big bronze nose for bumping people. Somebody in the middle has got a tickle."
ORIGIN = {
    "maker": "a small city with a great deal of coast",
    "today": "a flute",
    "needs": "nobody to sneeze",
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


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def rise(d):
    return R - 6 + 13 * math.sin(8 * d @ F + 3 * d @ S) + 7 * math.sin(10 * d @ S - 4 * d @ UP)


def galley(w, o, u, f, k, hue, trim, n, sail=1):
    # they all go in together
    s = np.cross(u, f)

    def at(x, z, y):
        return o + (f * x + s * z + u * y) * k
    long = 14 * n + 60
    parts = 2 * (n // 2) + 4
    step = 2 * long / parts
    for i in range(parts):
        x = -long + step * (i + 0.5)
        q = x / long
        b = 54 * (1 - abs(q) ** 3.2) + 7
        lift = 62 * max(0.0, abs(q) - 0.72) ** 1.3 * 2
        slope = 0.55 * q * abs(q) ** 1.6
        for h in range(4):
            y = 84 - 25 * h
            p = at(x, 0, y)
            if np.linalg.norm(p) < R - 8:
                continue
            for m in (-1, 1):
                w.part = "hull"
                w.plate(at(x, m * b * (1 - 0.13 * h), y + lift), W.unit(s * m - u * 0.22 + f * slope), W.unit(f - s * m * slope), (24 * k, 7 * k, step * 0.97 * k), (hue, W.BLUE, hue, trim)[h])
        w.part = "deck"
        w.plate(at(x, 0, 93 + lift), u, f, (min(30.0, 1.4 * b) * k, 7 * k, step * 0.97 * k), W.BLUE if i % 3 else trim)
    for i in range(n):
        x = -long * 0.76 + i * long * 1.52 / (n - 1)
        for m in (-1, 1):
            for row in range(3):
                a = at(x + 9 * row, m * 55, 84 - 22 * row)
                e = W.unit(at(x - 30 + 9 * row, m * (196 - 30 * row), 0))
                e = e * (rise(e) + 2)
                w.part = "oar"
                stick(w, a, a + (e - a) * 0.80, 6.5 * k, 6 * k, (C, A, B)[row] if hue != (C, A, B)[row] else W.BLUE)
                w.part = "blade"
                v = W.unit(e - a)
                w.plate(a + (e - a) * 0.90, W.unit(f - v * (f @ v)), v, (17 * k, 6 * k, 34 * k), W.BLUE)
            if k > 0.9:                                           # the top row. You can't see the others. Nor can they
                w.part = "rower"
                c = at(x - 5 + 9 * (i % 2 == 0) * 0, m * 34, 96)
                w.plate(c + u * 15 * k, W.unit(f + u * 0.3), W.unit(u - f * 0.3), (22 * k, 13 * k, 25 * k), trim if i != n // 2 + 1 or m < 0 else A)
                w.plate(c + u * 34 * k - f * 7 * k, f, u, (12 * k, 12 * k, 12 * k), W.BLUE)
    w.part = "ram"                                                # for bumping people
    for j in range(3):
        w.plate(at(long + 14 + 19 * j, 0, 20 + 46 * 0.3 - 3 * j), u, f, ((34 - 9 * j) * k, (26 - 6 * j) * k, 20 * k), A if hue != A else C)
    for m in (-1, 1):                                             # so that it knows where it is going
        c = at(long * 0.86, m * 34, 92)
        g = W.unit(s * m + f * 0.45)
        w.part = "eye"
        hoop(w, c + g * 7 * k, g, u, 15 * k, 7, 7 * k, 8 * k, (A if hue != A else C,), 0.0, 0.0, 1.0)
        w.plate(c + g * 8 * k, g, u, (13 * k, 7 * k, 13 * k), W.BLUE)
    w.part = "curl"
    for j in range(7):
        g = 0.4 + 0.42 * j
        w.plate(at(-long - 8 - 34 * math.sin(g) + 9 * j, 0, 138 + 17 * j - 1.4 * j * j), W.unit(f * math.cos(g * 0.8) + u * math.sin(g * 0.8)), W.unit(u * math.cos(g * 0.8) - f * math.sin(g * 0.8)), (19 * k, 8 * k, 26 * k), hue if j % 2 else trim)
    if sail:
        w.part = "mast"
        for h in range(6):
            w.plate(at(20, 0, 112 + 38 * h), f, u, (10 * k, 10 * k, 37 * k), trim)
        w.plate(at(20, 0, 322), u, s, (9 * k, 9 * k, 236 * k), trim)
        w.part = "sail"
        for i in range(6):
            for h in range(4):
                z = (i - 2.5) * 38
                g = 0.55 * math.cos(math.pi * (h + 0.5) / 4)
                w.plate(at(38 + 27 * math.sin(math.pi * (h + 0.5) / 4), z, 300 - 41 * h), W.unit(f + u * g), W.unit(u - f * g), (37 * k, 6 * k, 42 * k), hue if i % 2 else W.BLUE)
    return at, long


def ships(w):
    at, long = galley(w, UP * (R + 2), UP, F, 1.35, C, B, 25)
    person(w, at(-long * 0.80, 0, 100), UP, F, A, C, (1.6, 1.6), 1.15)
    w.part = "flute"
    stick(w, at(-long * 0.80 + 10, 0, 166), at(-long * 0.80 + 52, 4, 152), 8, 8, A)
    for i, x in enumerate((-0.42, 0.28, 0.52, 0.66)):
        person(w, at(long * x, 0, 98), UP, F, (B, A, B, A)[i], (C, W.BLUE)[i % 2], (0.4, 2.6) if i == 3 else (0.4, 1.4), 0.9)
        if i:
            w.part = "shield"
            hoop(w, at(long * x + 14, -30, 130), W.unit(F - S * 0.5), UP, 17, 7, 14, 8, (A if i % 2 else B,))
    for i, (a, r, look, hue, trim, n) in enumerate(((1.35, 1.42, 0.3, A, C, 9), (-1.35, 1.45, -0.2, B, A, 9), (2.6, 1.85, 0.8, A, B, 8), (0.25, 1.75, 2.9, B, C, 8), (4.2, 2.35, 1.2, C, A, 8))):
        d = spot(a, r)
        f = turned(d, F * math.cos(look) + S * math.sin(look) + UP * 0.01)
        galley(w, d * (R - 4), d, f, 0.72, hue, trim, n, 1)


def coast(w):
    for q, (a, r) in enumerate(((3.05, 1.45), (0.95, 2.1), (-1.0, 2.15), (3.1, 2.55))):
        e = spot(a, r)
        g, b = W.tangent_pair(e)
        for i in range(38):
            z = 0.30 * math.sqrt((i + 0.5) / 38)
            t = 2.399963 * i
            d = W.unit(e + (g * math.cos(t) + b * math.sin(t)) * z)
            h = 92 * (1 - z / 0.31) + 10
            w.part = "rock"
            w.plate(d * (R + h * 0.75), W.unit(d + (d - e) * 1.8), turned(d, g), (60, 34, 62), (W.BLUE, B, W.BLUE, C)[i % 4])
        c = e * (R + 98)
        s = np.cross(e, g)
        w.part = "temple"
        for h in range(2):
            w.plate(c + e * 11 * h, e, g, (104 - 16 * h, 9, 146 - 16 * h), W.BLUE)
        for x in range(5):
            for m in (-1, 1):
                w.plate(c + g * (x - 2) * 29 + s * m * 36 + e * 52, s, e, (13, 13, 72), C)
        for m in (-1, 1):
            w.plate(c + s * m * 24 + e * 104, W.unit(e + s * m * 0.45), g, (53, 8, 144), B)
        for i in range(9):
            t = math.tau * i / 9
            d = W.unit(e + (g * math.cos(t) + b * math.sin(t)) * 0.24)
            w.part = "tree"
            hoop(w, d * (R + 72), d, g, 13, 5, 56, 7, (A,), 0.18)


def sea(w):
    def paint(d, i, h):
        k = math.sin(8 * d @ F + 3 * d @ S) + 0.6 * math.sin(10 * d @ S - 4 * d @ UP)
        return ("sea", A if k > 1.0 else B if k < -1.15 else W.BLUE, (i + 2 * h) % 4 == 0 and d @ UP < 0.5, 0)
    ground(w, rise, 48, paint)
    w.part = "foam"
    for i in range(30):
        for m in (-1, 1):
            e = W.unit(P(-300 - 14 * i, m * (30 + 7 * i), 0)) if i < 15 else W.unit(P((i - 22) * 58, m * (240 + 12 * (i % 2)), 0))
            w.plate(e * (rise(e) + 22), e, turned(e, F), (12, 7, 34), W.BLUE if i % 3 else A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ships(w)
    coast(w)
    sea(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="fish")
    land.first(w, "man", "flute", "foam", "eye", "ram", "shield", "rower", "curl", "blade", "oar", "mast", "sail", "deck", "hull", "tree", "temple", "rock", "sea", "core")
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
    "whole": look(F * 640 + S * 700 + UP * 720, UP * 560, 104, UP),
    "oars": look(P(-470, 250, 40), P(60, 130, 60), 104, UP),
    "deck": look(P(-400, -50, 270), P(160, 0, 130), 104, UP),
    "eye": look(P(760, 190, 60), P(380, 0, 120), 104, UP),
    "above": look(UP * 1080 - F * 40, UP * 480, 104, S),
    "far": look(-F * 820 - S * 620 + UP * 380, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Blowintothisend", "cytoplasm": ("Overboard", "layers"), "sky": "Heavysea"}
FLORA = [
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Time", 4), ("Alucita", "Mass", 4), ("Micromys", "Charge", 4), ("Equus", "Space", 2), ("OrchidMantis", "Space", 4))]
HIVES = []
