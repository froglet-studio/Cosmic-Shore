"""One very small wooden house on one rock in the middle of a fast river.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "halfwayacrossforarest"
SEED = 4542
NAME = "They Only Stopped There for a Rest"
DESCRIPTION = "A wide green river in a gorge, and on a single rock in the middle of it a one roomed house with a pointed roof, planks for a veranda and nobody next door. The last one was washed away, and the six before it. Fly up the river and round the rock."
ORIGIN = {
    "maker": "three boys who wanted somewhere to sit",
    "today": "one rock, some planks and a boat to bring the stove",
    "needs": "a flood that has forgotten the way",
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


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def at_(t, z=0.0, y=0.0):
    """t along the street, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


HALF = 150.0


def rise(d):
    """a gorge that goes right round, with the river in the bottom of it"""
    x, z = flat(d)
    b = 24 * math.sin(3 * x / R + 0.6)
    q = abs(z - b)
    wall = smooth(HALF, HALF + 95, q)
    return R + 2 + wall * (132 + 34 * math.sin(5 * (d @ X) + 2) + 18 * math.sin(9 * (d @ F) + 4 * (d @ Z)))


def rock(w):
    w.part = "rock"
    for lay in range(5):
        n = 13 - 2 * lay
        for i in range(n):
            a = math.tau * (i + 0.5 * lay) / n
            r = (62 - 9 * lay) * (1 + 0.16 * math.sin(2 * a + 1))
            v = F * math.cos(a) * 1.25 + S * math.sin(a)
            w.plate(UP * (R + 14 + 19 * lay) + v * r, W.unit(W.unit(v) + UP * 0.35 + S * 0.2 * math.sin(3 * i)), W.unit(np.cross(UP, v)), (24, 24, 34), B if (i + lay) % 3 else W.BLUE)
    k = 1.75
    c = UP * (R + 104)
    w.part = "deck"
    for i in range(7):
        w.plate(c + S * 0 + F * 27 * (i - 3), UP, S, (25, 8, 176), C if i % 2 else W.BLUE)
    w.part = "stilt"
    for x in (-74, 74):
        for z in (-70, 70):
            stick(w, UP * (R + 20) + F * x * 0.9 + S * z * 0.85, c + F * x + S * z - UP * 6, 9, 9, W.BLUE)
    w.part = "window"
    for z in (-26, 26):
        w.plate(c + F * 61 + S * z + UP * 34, F, UP, (22, 6, 26), A)
    w.part = "house"
    for g in (-1, 1):
        for h in range(3):
            w.plate(c + F * 54 * g + UP * (16 + 22 * h), F, S, (20, 9, 104), C if h % 2 else B)
            w.plate(c + S * 56 * g + UP * (16 + 22 * h), S, F, (20, 9, 92), C if h % 2 else B)
    w.part = "roof"
    for g in (-1, 1):
        for h in range(3):
            w.plate(c + S * (62 - 24 * h) * g + UP * (80 + 26 * h), W.unit(UP * 0.72 + S * g), F, (33, 8, 138), W.BLUE if h == 1 else B)
    w.plate(c + F * 28 + S * 22 + UP * 152, F, UP, (13, 13, 38), W.BLUE)
    person(w, c + F * 78 - S * 58 + UP * 6, UP, F, A, W.BLUE, (0.9, 0.9), 0.95)
    person(w, c + F * 78 + S * 40 + UP * 6, UP, W.unit(F - S * 0.4), B, C, (0.4, 2.3), 0.95)
    w.part = "boat"
    b = UP * (R + 15) + F * 128 + S * 24
    for j in range(4):
        for e in (-1, 1):
            w.plate(b + F * 25 * (j - 1.5) + S * e * (15 - 4 * abs(j - 1.5)), W.unit(S * e + UP * 0.6), F, (24, 7, 24), C)


def river(w):
    w.part = "stream"                                             # it goes past on both sides and does not say sorry
    for row in range(-5, 6):
        for i in range(112):
            x = math.tau * R * (i + 0.5 * (row % 2)) / 112
            t = x / R
            b = 24 * math.sin(3 * t + 0.6)
            z = b + 25 * row
            near = math.cos(t)
            if near > 0.9:
                g = 74 * math.exp(-((R * math.sin(t)) / 118) ** 2)
                z += g * (1 if row >= 0 else -1) * math.exp(-abs(row) / 4.0)
                if row == 0 and abs(math.sin(t)) < 0.24:
                    continue
            d = W.unit(at(x, z, 0))
            e = W.unit(at(x + 12, z + 24 * (math.sin(3 * (x + 12) / R + 0.6) - math.sin(3 * t + 0.6)), 0))
            v = W.unit(e - d * (e @ d))
            y = 10 + 6 * math.sin(9 * t + 1.7 * row)
            w.plate(d * (R + y), W.unit(d + v * 0.3 * math.cos(9 * t + 1.7 * row)), v, (21, 7, 25), W.BLUE if (3 * i + row * row) % 7 == 0 or (near > 0.94 and abs(row) < 2) else A)


def gorge(w):
    def clear(d, x, z):
        q = abs(z - 24 * math.sin(3 * x / R + 0.6))
        return q < HALF + 24

    def put(k, d, x, z):
        w.part = "tree"
        f = turned(d, UP + S * 0.1)
        c = d * rise(d)
        hue = (C, B, A)[k % 3] if k % 4 else W.BLUE
        w.plate(c + d * 16, f, d, (9, 9, 30), W.BLUE)
        for h in range(3):
            hoop(w, c + d * (32 + 24 * h), d, f, 27 - 7 * h, 6, 28, 8, (hue,), tilt=0.7, off=0.3 * h)
    spread(w, 260, clear, put)
    w.part = "stone"
    for i in range(34):
        x = 137.5 * i
        t = x / R
        z = 24 * math.sin(3 * t + 0.6) + (HALF - 10) * (1 if i % 2 else -1)
        d = W.unit(at(x, z, 0))
        if d @ UP > 0.97:
            continue
        f = turned(d, F * math.cos(i) + S * math.sin(i) + UP * 0.3)
        w.plate(d * (R + 20), W.unit(d + f * 0.3), f, (28, 24, 36), W.BLUE)

    def paint(d, i, h):
        x, z = flat(d)
        q = abs(z - 24 * math.sin(3 * x / R + 0.6))
        if q < HALF - 4:
            return None if q < 125 else ("shore", W.BLUE, False, 6)
        if q < HALF + 88:
            return ("cliff", W.BLUE if (i + h) % 4 == 0 else (B if h % 2 else C), False, 0)
        return ("hill", (B if z > 0 else C) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 62, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(3 * q + 4 * lat) > 0.3 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rock(w)
    river(w)
    gorge(w)
    core(w)
    air.fill(w, "fish", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="tree")
    land.first(w, "hat", "arm", "man", "window", "boat", "stilt", "deck", "roof", "house", "rock", "stream", "stone", "tree", "shore", "cliff", "hill", "core", "core")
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
    "whole": look(F * 480 + S * 300 + UP * 960, UP * 520, 104, UP),
    "river": look(at(330, 70, 74), at(-60, -10, 130), 104, UP),
    "house": look(at(190, -120, 210), at(-10, 10, 130), 104, UP),
    "round": look(at(2.1 * R, 20, 90), at(2.75 * R, 0, 40), 106, W.unit(at(2.4 * R, 0, 0))),
    "up": look(at(60, 104, 46), at(-90, 40, 190), 108, UP),
    "far": look(-F * 520 + S * 620 + UP * 720, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Spillikins", "cytoplasm": ("Oakfall", "layers"), "sky": "Whichnumber"}
FLORA = [
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cygnus", "Charge", 4), ("Sunbittern", "Mass", 4), ("Tiger", "Space", 2), ("Badger", "Time", 4), ("Crayfish", "Charge", 2))]
HIVES = []
