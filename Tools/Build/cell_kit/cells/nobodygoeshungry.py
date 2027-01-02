"""A kitchen that gives a hot dinner to a hundred thousand people every day, and nobody pays.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodygoeshungry"
SEED = 4285
NAME = "Sit Down Wherever There Is a Space"
DESCRIPTION = "It has never been shut, not for one meal in four hundred years. The lentils are in pots that you could park a car in, and they are stirred with paddles as long as a boat. There is a hill of flour, a machine that throws out flat round bread, and a hall where everybody sits down on the floor in long rows, whoever they are, and somebody comes along with a bucket. Afterwards everybody washes up, and it sounds like a thunderstorm. Fly over the pots through the steam, along the rows in the hall, and through the washing up"
ORIGIN = {
    "maker": "somebody who was asked for a bit of bread",
    "today": "lentils, flour, and a hundred thousand plates",
    "needs": "everybody who has got a hand",
}
G0 = 456.0
H = W.frame([0.92, 0.26, 0.28], [0.18, 0.92, 0.38])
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
    return R + 2


def sit(w, c, d, f, hue, hat, k=1.0):
    s = np.cross(d, f)
    w.part = "sitter"
    w.plate(c + d * 34 * k, f, d, (30 * k, 17 * k, 38 * k), hue)
    w.plate(c + d * 63 * k, d, f, (17 * k, 18 * k, 17 * k), C)
    w.plate(c + d * 76 * k, d, f, (22 * k, 9 * k, 22 * k), hat)
    w.plate(c + d * 9 * k + f * 15 * k, d, s, (30 * k, 13 * k, 46 * k), W.BLUE)


def pot(w, c, d, f, r, hue, who):
    s = np.cross(d, f)
    n = max(10, int(math.tau * r / 38))
    w.part = "spoon"                                              # a paddle as long as a boat
    a = 0.7 * who
    o = f * math.cos(a) + s * math.sin(a)
    p = c + d * (r * 0.86) - o * r * 0.30
    e = c + d * (r * 1.02 + 66) + o * (r + 44)
    stick(w, p, e, 10, 10, W.BLUE)
    w.plate(p + W.unit(p - e) * 16, W.unit(np.cross(p - e, np.cross(d, o))), W.unit(p - e), (40, 9, 44), W.BLUE)
    b = c + o * (r + 56) + d * r * 0.62
    w.part = "stand"
    w.plate(b, d, o, (62, 9, 54), W.BLUE)
    for m in (-1, 1):
        stick(w, b + np.cross(d, o) * m * 25 - d * r * 0.60, b + np.cross(d, o) * m * 25 - d * 6, 8, 8, W.BLUE)
    person(w, b + d * 5 + o * 6, d, -o, (A, B)[who % 2], (B, A)[who % 2], (1.6, 1.4), 0.95)
    w.part = "lentil"                                             # round and round
    for h in range(4):
        q = r * (0.86 - 0.24 * h)
        m = max(4, int(math.tau * q / 40))
        for j in range(m):
            g = math.tau * (j + 0.4 * h) / m
            v = f * math.cos(g) + s * math.sin(g)
            w.plate(c + d * (r * 0.80 - 5 * h) + v * q, W.unit(d + v * 0.12), W.unit(np.cross(d, v) + v * 0.25), (r * 0.21, 8, math.tau * q / m * 0.90), C if (j + 2 * h) % 5 else B)
    w.part = "pot"
    for h in range(4):
        g = 0.18 + 0.36 * h
        rr = r * (math.sin(g + 0.42) if h < 3 else 1.0)
        hoop(w, c + d * r * (0.18 + 0.25 * h), d, f, rr, n, r * 0.27, 10, (hue,) if h != 2 else (hue, W.BLUE), (-0.75, -0.4, -0.12, 0.0)[h], 0.5 * (h % 2))
    hoop(w, c + d * r * 1.10, d, f, r * 1.06, n, 12, 24, (W.BLUE,))
    w.part = "fire"
    for j in range(9):
        g = math.tau * j / 9
        v = f * math.cos(g) + s * math.sin(g)
        for m in (0, 1):
            w.plate(c + v * r * (0.62 + 0.16 * m) + d * (13 + 4 * (j % 3)), np.cross(d, v), W.unit(d + v * 0.4 * math.sin(3 * j + m)), (13, 7, 27 + 7 * ((j + m) % 3)), C)
    w.part = "steam"
    x = c + d * (r * 1.3 + 14)
    for j in range(4):
        v = W.unit(d + f * 0.35 * math.sin(1.1 * j + who) + s * 0.35 * math.cos(1.3 * j + who))
        hoop(w, x, v, f, r * (0.28 + 0.10 * j), 6 + j, 23, 6, (W.BLUE,), 0.15)
        x = x + v * 36


def pots(w):
    pot(w, UP * (R + 8), UP, F, 158.0, B, 0)
    for i in range(8):
        d = spot(math.tau * i / 8 + 0.2, 0.80 + 0.05 * (i % 2))
        pot(w, d * (R + 8), d, turned(d, UP), 74.0 + 8 * (i % 2), (A, B)[i % 2], i + 1)


def bread(w):
    # it throws them out one a second
    d = spot(0.6, 1.42)
    f = turned(d, spot(0.6, 1.9) - d)
    s = np.cross(d, f)
    c = d * (R + 4)
    w.part = "machine"
    for x in range(3):
        for m in (-1, 1):
            w.plate(c + f * (56 * x - 66) + s * m * 44 + d * 46, s, f, (84, 9, 53), B if x % 2 else W.BLUE)
        w.plate(c + f * (56 * x - 66) + d * 92, d, f, (92, 9, 53), B)
    w.plate(c - f * 97 + d * 46, f, s, (84, 9, 84), B)
    for j in range(3):
        hoop(w, c + f * 66 + s * (28 * j - 28) + d * 38, s, f, 15, 7, 24, 7, (C, W.BLUE))
    w.part = "bread"
    for j in range(11):
        g = j / 10
        p = c + f * (98 + 172 * g) + d * (44 + 190 * g * (1.12 - g)) + s * 26 * math.sin(2.4 * j)
        p = p if np.linalg.norm(p) > R + 26 else W.unit(p) * (R + 26)
        v = W.unit(d + f * 0.7 * math.sin(1.9 * j) + s * 0.4 * math.cos(2.7 * j))
        a, b = W.unit(np.cross(v, s)), W.unit(np.cross(v, f))
        for m in (0, 1):
            w.plate(p, v, a if m == 0 else W.unit(a + np.cross(v, a)), (30, 7 - m, 30), C)
    e = spot(0.6, 2.02)
    for j in range(7):
        w.plate(e * (R + 12 + 10 * j) + turned(e, F) * 5 * math.sin(2 * j), e, turned(e, F + S * j * 0.3), (46, 8, 46), C)
    for m in (-1, 1):
        q = W.unit(e * R + np.cross(e, turned(e, d)) * m * 70)
        person(w, q * (R + 4), q, turned(q, d - q), (A, B)[m > 0], C, (2.4, 2.2), 0.95)
    e = spot(1.4, 1.55)                                           # and that is only flour
    f = turned(e, UP)
    s = np.cross(e, f)
    w.part = "flour"
    for h in range(5):
        r = 104 - 22 * h
        hoop(w, e * (R + 16 + 27 * h), e, f, r, max(5, int(math.tau * r / 44)), 38, 9, (W.BLUE,), 0.95, 0.5 * (h % 2))
    for m in (-1, 1):
        q = W.unit(e * R + s * m * 138)
        person(w, q * (R + 4), q, turned(q, e - q), W.BLUE, B, (0.9, 1.4), 0.95)
        w.part = "shovel"
        stick(w, q * (R + 66), q * (R + 22) - s * m * 40, 6, 6, W.BLUE)


def hall(w):
    # whoever they are
    for row in range(7):
        y = 1.62 + 0.19 * row
        x = math.sin(y)
        n = max(6, int(math.tau * R * x / 58))
        for j in range(n):
            a = math.tau * (j + 0.5) / n
            d = spot(a, y)
            m = math.atan2(math.sin(a - 0.95), math.cos(a - 0.95))
            if abs(m) < 0.62 and row < 4 or abs(m) > 2.75:
                continue
            f = turned(d, UP) * (1 if row % 2 else -1)
            if (j + 3 * row) % 17 == 4:
                continue                                          # there is a space
            sit(w, d * (R + 5), d, f, (A, B, W.BLUE, C)[(j + 2 * row) % 4], (B, C, A)[(j * 2 + row) % 3], 0.82)
            e = W.unit(d * R + f * 47)
            w.part = "plate"
            w.plate(e * (R + 11), e, turned(e, f), (23, 6, 23), W.BLUE)
            if j % 9 == 2:
                g = W.unit(d * R + f * 44 + np.cross(d, f) * 30)
                person(w, g * (R + 5), g, turned(g, -f), W.BLUE, C, (1.1, 0.5), 0.9)
                w.part = "bucket"
                hoop(w, g * (R + 26) + np.cross(g, f) * 27, g, f, 10, 6, 21, 5, (A,), -0.15)


def washing(w):
    # and it sounds like a thunderstorm
    for k in range(3):
        a = 0.95 + math.pi + 0.0
        y = 1.52 + 0.28 * k
        for j in range(5):
            d = spot(a + (j - 2) * 0.155 / math.sin(y), y)
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (R + 4)
            w.part = "tap"
            w.plate(c + d * 35, d, s, (32, 7, 66), A)
            w.part = "trough"
            for m in (-1, 1):
                w.plate(c + f * m * 23 + d * 24, f, s, (42, 8, 68), W.BLUE)
            for m in (-1, 1):
                w.part = "dish"
                w.plate(c + s * m * 18 + d * 48 + f * 5 * math.sin(j + m), W.unit(d + f * 0.7 * math.sin(3 * j + m)), s, (24, 5, 24), W.BLUE)
            if (j + k) % 2 == 0:
                g = W.unit(d * R + f * 56)
                person(w, g * (R + 4), g, turned(g, -f), (B, C, A)[(j + k) % 3], (C, A, B)[(j + k) % 3], (1.1, 1.1), 0.9)
            else:
                w.part = "dish"
                e = W.unit(d * R + f * 58)
                for h in range(7):
                    w.plate(e * (R + 9 + 10 * h) + s * 3 * math.sin(2 * h + j), e, turned(e, s), (32, 7, 32), W.BLUE if h % 3 else A)


def floor(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        a = math.atan2(d @ S, d @ F)
        if q < 1.16:
            return ("tiles", W.BLUE if (i + h) % 2 else B, False, 0)
        if math.cos(a - 0.95 - math.pi) > 0.86 and q < 2.3:
            return ("wet", A, False, 0)
        k = math.floor((q - 1.53) / 0.19)
        return ("mat", (C, W.BLUE)[k % 2] if q > 1.5 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pots(w)
    bread(w)
    washing(w)
    hall(w)
    floor(w)
    core(w)
    air.fill(w, "pot", "train", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="spoon")
    land.first(w, "hat", "man", "sitter", "spoon", "stand", "bread", "shovel", "machine", "lentil", "fire", "pot", "steam", "flour", "bucket", "plate", "tap", "dish", "trough", "tiles", "mat", "wet", "core")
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
    "whole": look(F * 640 + S * 420 + UP * 940, UP * 420, 104, UP),
    "pot": look(UP * (R + 340) + F * 175 + S * 40, UP * (R + 120), 104, UP),
    "pots": look(spot(0.6, 0.50) * (R + 210), spot(0.98, 0.82) * (R + 60), 104, UP),
    "hall": look(spot(2.45, 1.72) * (R + 120), spot(2.45, 2.35) * (R + 20), 104, spot(2.45, 1.9)),
    "bread": look(spot(0.25, 1.75) * (R + 210), spot(0.65, 1.62) * (R + 80), 104, spot(0.5, 1.5)),
    "far": look(-F * 860 - S * 560 + UP * 380, UP * 90, 104, UP),
}
PARTS = {"nucleus": "Baskets", "membrane": "Dresser", "cytoplasm": ("Spice", "layers"), "sky": "Domes"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Grapevine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raphus", "Time", 4), ("Flyingfish", "Charge", 5), ("Fregata", "Space", 4), ("Zebra", "Mass", 2), ("Chlamyphorus", "Charge", 4))]
HIVES = []
