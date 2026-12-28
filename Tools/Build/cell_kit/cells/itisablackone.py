"""Ten thousand bicycles parked outside a station, on three floors, and somebody who left theirs here this morning.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itisablackone"
SEED = 4222
NAME = "It Is a Black One with a Basket"
DESCRIPTION = "Ten thousand bicycles parked outside a station, on three floors, and somebody who left theirs here this morning. It is a black one with a basket. There are six thousand and eleven of those. He has tried the key in forty. Some have been here so long that there is a bush in them. A train has just come in, with nine hundred more people on it who all know exactly where theirs is."
ORIGIN = {
    "maker": "a station, and a flat country",
    "today": "a key that does not fit",
    "needs": "the nine hundred to go home",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.93, 0.05, 0.34])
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
    return R - 2


def bike(w, c, d, f, k, hue, basket=0, bush=0):
    # yours has got a bell on it
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "wheel"
    for x in (-31, 31):
        hoop(w, at(x, 0, 25), s, d, 21 * k, 6, 6 * k, 6 * k, (W.BLUE,), 0.0, 0.5)
    w.part = "frame"
    stick(w, at(-31, 0, 25), at(-10, 0, 52), 7 * k, 7 * k, hue)
    stick(w, at(-10, 0, 50), at(24, 0, 54), 8 * k, 8 * k, hue)
    stick(w, at(-3, 0, 20), at(24, 0, 50), 8 * k, 8 * k, hue)
    stick(w, at(31, 0, 25), at(23, 0, 70), 7 * k, 7 * k, hue)
    w.plate(at(-14, 0, 60), d, f, (12 * k, 6 * k, 21 * k), hue)
    w.plate(at(21, 0, 73), d, s, (7 * k, 6 * k, 42 * k), hue)
    if basket:
        w.part = "basket"
        w.plate(at(43, 0, 63), f, d, (26 * k, 20 * k, 19 * k), C)
    if bush:                                                      # not lately
        w.part = "bush"
        for j in range(5):
            a = math.tau * j / 5
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(at(0, 0, 47 + 9 * (j % 2)) + o * 25 * k, W.unit(o + d * 0.5), W.unit(d - o * 0.5), (25 * k, 7 * k, 34 * k), A)


ROWS = ((0.42, 0, B), (0.68, 0, A), (0.68, 1, C), (1.00, 0, A), (1.00, 1, B), (1.30, 0, C), (1.30, 1, A), (1.60, 0, B))


def bikes(w):
    n = 0
    for q, (r, up, hue) in enumerate(ROWS):
        many = round(math.tau * math.sin(r) * (R + 128 * up) / 47)
        for i in range(many):
            if i % 14 == 13 or (i * 7 + q) % 23 == 0:
                continue
            a = math.tau * i / many
            d = spot(a, r)
            f = turned(d, UP * (1 if q % 2 else -1))
            n += 1
            bike(w, d * (R + 6 + 128 * up), d, f, 0.96, hue if (i // 5) % 3 else W.BLUE, n % 3 == 0, n % 31 == 7)
        if up:                                                    # upstairs. You have to lift it
            plates = round(many * 47 / 62)
            for i in range(plates):
                a = math.tau * i / plates
                d = spot(a, r)
                w.part = "floor"
                w.plate(d * (R + 124), d, turned(d, UP), (59, 9, 104), W.BLUE if i % 4 else hue)
                if i % 4 == 0:
                    f = turned(d, UP)
                    for m in (-1, 1):
                        w.part = "post"
                        w.plate(d * (R + 62) + f * m * 46, f, d, (10, 10, 112), hue)


def him(w):
    d = spot(0.7, 0.16)
    f = turned(d, F)
    person(w, d * (R + 6), d, f, C, A, (0.4, 1.3), 1.15)
    w.part = "key"
    s = np.cross(d, f)
    e = d * (R + 80) + s * 62 + f * 12
    hoop(w, e, f, d, 13, 6, 6, 6, (A,))
    stick(w, e + s * 14, e + s * 46, 7, 7, A)
    for i in range(16):                                           # everybody else knows exactly
        a = math.tau * i / 16 + 0.1
        r = (0.55, 0.84, 1.15, 1.46)[i % 4]
        d = spot(a, r)
        f = turned(d, np.cross(d, UP) * (1 if i % 2 else -1))
        person(w, d * (R + 6), d, f, (A, B, C)[i % 3], (C, A, B)[i % 3], ((0.4, 0.5), (1.2, 0.4), (0.3, 2.6))[i % 3], 0.84)


def clock(w):
    w.part = "tower"
    for h in range(6):
        c = UP * (R + 26 + 46 * h)
        k = 25 - 2 * h
        for o, g in ((F, S), (S, F), (-F, S), (-S, F)):
            w.plate(c + o * k, o, UP, (2 * k - 7, 8, 44), B if h % 2 else W.BLUE)
    c = UP * (R + 330)
    for o, g in ((F, S), (S, -F), (-F, -S), (-S, F)):
        w.part = "face"
        hoop(w, c + o * 46, o, UP, 33, 10, 9, 9, (C,))
        w.plate(c + o * 41, o, UP, (50, 6, 50), W.BLUE)
        w.part = "hand"                                           # it is ten past six
        stick(w, c + o * 50, c + o * 50 + g * 21 + UP * 12, 6, 6, A)
        stick(w, c + o * 50, c + o * 50 - UP * 19, 7, 6, A)
    w.part = "tower"
    for h in range(3):
        w.plate(c + UP * (50 + 18 * h), UP, F, (88 - 30 * h, 13, 88 - 30 * h), B)


def train(w):
    # nine hundred more
    for q in range(2):
        for i in range(17):
            t = math.pi + (i - 8) * 0.128 + 0.02 * q
            z = -74 if q else 74
            c = run(t, z, 0)
            d = W.unit(c)
            f = W.unit(F * math.cos(t) - UP * math.sin(t))
            s = np.cross(d, f)
            if i % 6 == 5:
                continue
            w.part = "train"
            for m in (-1, 1):
                w.plate(c + s * m * 34 + d * 34, s, f, (31, 8, 58), (C, B)[q])
                w.plate(c + s * m * 34 + d * 77, s, f, (15, 8, 58), (C, B)[q])
                w.part = "window"
                w.plate(c + s * m * 33 + d * 59, s, f, (17, 6, 34), A)
                w.part = "train"
            w.plate(c + d * 91, d, f, (70, 9, 58), W.BLUE)
    for m in (-1, 0, 1):
        for i in range(20):
            t = math.pi + (i - 9.5) * 0.115
            z = m * 158
            d = W.unit(run(t, z))
            w.part = "platform"
            w.plate(d * (R + 14), d, turned(d, F * math.cos(t) - UP * math.sin(t)), (62 if m else 42, 20, 52), W.BLUE if i % 4 else C)
            if m and i % 2 == 0:
                person(w, d * (R + 25), d, turned(d, F * math.cos(3 * i) + S * m), (A, B, C)[i % 3], (C, W.BLUE, A)[(i // 2) % 3], ((0.4, 0.4), (0.3, 1.4))[i % 4 // 2], 0.74)
    for i in range(9):
        t = math.pi + (i - 4) * 0.26
        for m in (-1, 1):
            d = W.unit(run(t, m * 178))
            f = turned(d, S * m)
            w.part = "roof"
            w.plate(d * (R + 84), S, d, (13, 13, 118), B)
            for j in (-1, 1):
                w.plate(d * (R + 152 + 6) + f * j * 34, W.unit(d - f * j * 0.35), f, (108, 8, 64), B if j > 0 else C)


def ground_floor(w):
    def paint(d, i, h):
        r = math.acos(max(-1.0, min(1.0, d @ UP)))
        if r < 1.78:
            return ("yard", W.BLUE if (i + h) % 5 else B, False, 0)
        return ("yard", (W.BLUE, B, W.BLUE, C)[(i // 2 + h) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    him(w)
    clock(w)
    bikes(w)
    train(w)
    ground_floor(w)
    core(w)
    land.first(w, "man", "key", "hand", "face", "window", "basket", "frame", "bush", "wheel", "post", "tower", "train", "floor", "platform", "roof", "yard", "core")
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
    "whole": look(F * 640 + S * 440 + UP * 860, UP * 480, 104, UP),
    "him": look(spot(0.2, 0.62) * (R + 210), spot(0.7, 0.05) * (R + 60), 104, UP),
    "row": look(spot(0.0, 0.84) * (R + 78), spot(0.75, 0.86) * (R + 90), 104, spot(0.0, 0.84)),
    "above": look(UP * 1020 - S * 90, UP * 480, 104, F),
    "train": look(run(2.35, 10, 140), run(3.1, 40, 50), 104, W.unit(run(2.35))),
    "far": look(-F * 860 - S * 480 + UP * 330, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Pennyfarthings", "membrane": "Hehasgotthebottom", "cytoplasm": ("Pockets", "even"), "sky": "Leavingtown"}
FLORA = [
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Harvestman", "Space", 4), ("Earwig", "Time", 4), ("WeaverBird", "Charge", 4), ("Greyhound", "Mass", 4), ("Dachshund", "Space", 4))]
HIVES = []
