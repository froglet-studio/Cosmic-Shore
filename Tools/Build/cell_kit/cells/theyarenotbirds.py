"""A thorny tree in a dry stony country, with forty goats standing in the top of it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theyarenotbirds"
SEED = 4208
NAME = "They Are Not Birds, I Asked"
DESCRIPTION = "A thorny tree in a dry stony country, with forty goats standing in the top of it. There is nothing to eat on the ground, so one of them had a look upstairs. They can stand on a branch as thick as your wrist, with all four feet together, and they do not hold on. The man whose goats they are is sitting underneath with a pot of tea and an umbrella."
ORIGIN = {
    "maker": "a dry stony country, and one goat who had a look",
    "today": "forty goats who saw it",
    "needs": "you to sit down",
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


def rise(d):
    q = max(0.0, 1 - math.acos(max(-1.0, min(1.0, d @ UP))) / 0.7)
    return R - 6 + (1 - q) * 30 * math.sin(4.2 * d @ F + 1.3) * math.cos(3.7 * d @ S + 0.4) + 14 * math.sin(6 * d @ UP + 2 * d @ F)


def goat(w, c, u, f, k, n):
    # it does not hold on
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    col = C if n % 5 else W.BLUE
    w.part = "leg"
    for x in (-17, 17):
        for m in (-1, 1):
            stick(w, c + (f * x * 0.42 + s * m * 5) * k, c + (f * x + s * m * 8 + u * 34) * k, 7 * k, 7 * k, W.BLUE)
    w.part = "goat"
    for i in range(3):
        w.plate(c + (f * (i - 1) * 19 + u * (45 + (i == 2) * 2)) * k, f, u, (25 * k, 18 * k, (27, 30, 30)[i] * k), col if i != 1 or n % 3 else W.BLUE)
    w.plate(c + (f * 34 + u * 62) * k, W.unit(f - u * 0.7), W.unit(u + f * 0.6), (14 * k, 13 * k, 28 * k), col)
    w.plate(c + (f * 51 + u * 74 - u * 3 * (n % 3)) * k, u, W.unit(f - u * 0.3), (13 * k, 14 * k, 26 * k), col)
    w.plate(c + (f * 53 + u * 59) * k, f, u, (6 * k, 5 * k, 15 * k), W.BLUE)
    w.plate(c - (f * 34 - u * 60) * k, f, W.unit(u - f * 0.3), (9 * k, 6 * k, 15 * k), col)
    w.part = "horn"
    for m in (-1, 1):
        w.plate(c + (f * 39 + u * 92 + s * m * 6) * k, f, W.unit(u - f * 0.5 + s * m * 0.3), (6 * k, 6 * k, 23 * k), A)
        w.plate(c + (f * 28 + u * 104 + s * m * 11) * k, u, W.unit(-f + s * m * 0.4), (6 * k, 5 * k, 15 * k), A)
        w.plate(c + (f * 41 + u * 79 + s * m * 14) * k, u, s, (7 * k, 4 * k, 15 * k), col)


ENDS = []


def grow(w, p, v, r, n, seed):
    # up, and then along, and then somebody stands on it
    k = 3 if n > 1 else 2
    long = (62, 60, 54, 58)[n]
    for i in range(k):
        a = seed * 2.1 + i * 1.7 + n
        side = W.unit(np.cross(v, UP) + 1e-3 * F)
        up = np.cross(side, v)
        flat = UP * (v @ UP)
        v = W.unit(v + side * 0.26 * math.sin(a) + up * 0.20 * math.cos(1.3 * a) - flat * (0.10 if n < 3 else 0))
        q = p + v * long
        w.part = "bough"
        stick(w, p, q, r, r, B, 0.95)
        p, r = q, r * 0.88
        if n == 0 or n == 1 and i == 0:
            ENDS.append((p, v, n))
    if n == 0:
        return
    side = W.unit(np.cross(v, UP) + 1e-3 * F)
    for m in ((-1, 1) if n < 3 else (-1, 0, 1)):
        o = W.unit(v + side * m * 0.75 + UP * (0.10 if m else 0.22))
        grow(w, p, o, r * 0.80, n - 1, seed + m * 1.3 + 0.7 * n)


def tree(w):
    ENDS.clear()
    w.part = "bough"
    base = UP * (R - 12)
    for i in range(6):                                            # an old one, all twisted
        a = math.tau * i / 6
        o = F * math.cos(a) + S * math.sin(a)
        stick(w, base + o * 78 - UP * 10, base + o * 30 + UP * 34, 24, 24, B)
    for h in range(3):
        for i in range(6):
            a = math.tau * (i + 0.5 * h) / 6
            o = F * math.cos(a) + S * math.sin(a)
            w.plate(base + o * (33 - 2 * h) + UP * (42 + 36 * h), o, W.unit(UP + np.cross(UP, o) * 0.45), (32, 13, 40), B if (i + h) % 3 else C)
    top = base + UP * 146
    for i in range(5):
        a = math.tau * i / 5 + 0.3
        o = F * math.cos(a) + S * math.sin(a)
        grow(w, top + o * 14, W.unit(o + UP * (0.50 if i % 2 else 0.80)), 27, 3, i * 2.7 + 1)


def standing(w):
    # forty. He has counted them twice
    seats = []
    for p, v, n in sorted(ENDS, key=lambda e: -(e[0] @ UP)):
        if any(np.linalg.norm(p - q) < 112 for q, _ in seats) or len(seats) >= 40:
            continue
        seats.append((p, v))
    for i, (p, v) in enumerate(seats):
        o = W.unit(p - UP * (p @ UP))
        s = np.cross(UP, o)
        goat(w, p + UP * 6, UP, (o, s, o * 0.6 - s, o + s * 0.7, -s)[i % 5], 1.42 + 0.35 * ((i * 0.618) % 1.0), i)


def leaves(w):
    w.part = "leaf"
    for i, (p, v, n) in enumerate(ENDS):
        if n:
            continue
        for j in range(2):
            a = math.tau * j / 2 + i
            side = W.unit(np.cross(v, UP) + 1e-3 * F)
            o = W.unit(side * math.cos(a) + np.cross(side, v) * math.sin(a) + v * 0.6)
            w.plate(p + o * 20 - UP * 7, W.unit(np.cross(o, v) + UP * 0.3), o, (15, 6, 29), A)


def below(w):
    # his name for that one is Mohammed's Mother-in-Law
    d = spot(5.6, 0.36)
    c, f = d * (rise(d) + 2), turned(d, UP * 0.4 + S)
    s = np.cross(d, f)
    w.part = "rug"
    for i in range(4):
        w.plate(c + s * (i - 1.5) * 27 + d * 2, d, f, (25, 6, 92), (B, A, C, B)[i])
    person(w, c - f * 18 - d * 20, d, f, W.BLUE, C, (0.9, 1.2), 0.86)
    w.part = "tea"
    q = c + f * 26 + d * 14
    hoop(w, q, d, f, 9, 6, 19, 7, (C,))
    w.plate(q + d * 13, d, f, (10, 7, 10), A)
    stick(w, q + f * 9, q + f * 22 + d * 11, 6, 6, C)
    w.part = "umbrella"
    stick(w, c - s * 38, c - s * 38 + d * 122, 7, 7, B)
    hoop(w, c - s * 38 + d * 116, d, f, 34, 8, 42, 6, (B, C), 1.5)
    for i, (a, r) in enumerate(((0.4, 0.55), (0.62, 0.68), (2.3, 0.5), (3.6, 0.62), (4.4, 0.52))):       # the ones who are not allowed yet
        e = spot(a, r)
        goat(w, e * (rise(e) + 1), e, turned(e, UP), (0.95, 0.5, 0.9, 0.52, 0.55)[i], i + 40)
    e = spot(1.35, 0.48)                                          # and somebody who has stopped the car
    person(w, e * (rise(e) + 2), e, turned(e, UP), A, B, (1.9, 1.9), 0.72)


PUT = []


def stones(w):
    PUT.clear()
    for n in range(500):
        z = 1 - 2 * ((n * 0.7549) % 1.0)
        a = math.tau * ((n * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ UP > 0.72 or any(d @ q > math.cos(0.36) for q in PUT):
            continue
        PUT.append(d)
        m = len(PUT)
        f = turned(d, F * math.cos(m) + S * math.sin(m) + UP * 0.1)
        s = np.cross(d, f)
        c = d * (rise(d) - 4)
        if m % 3 == 0:                                            # more of them. You can see where this is going
            w.part = "bough"
            stick(w, c, c + d * 74 + f * 14, 22, 22, B)
            for i in range(5):
                o = f * math.cos(math.tau * i / 5) + s * math.sin(math.tau * i / 5)
                stick(w, c + d * 74 + f * 14 + o * 8, c + d * 128 + f * 14 + o * 66, 12, 12, C)
                w.part = "leaf"
                w.plate(c + d * 138 + f * 14 + o * 78, W.unit(d + o * 0.4), o, (44, 9, 46), A)
                w.part = "bough"
            goat(w, c + d * 128 + f * 14 + f * 64 + d * 14, d, s, 0.85, m)
        else:
            w.part = "stone"
            k = 0.7 + 0.7 * ((m * 0.618) % 1.0)
            for h in range(3):
                hoop(w, c + d * (14 + 25 * h) * k, d, f, (40, 34, 19)[h] * k, 8 - h, 28 * k, 13, (W.BLUE, C, W.BLUE, B), (0.1, 0.4, 1.0)[h], 0.5 * (h % 2), 0.8)


def country(w):
    def paint(d, i, h):
        k = math.sin(4.2 * d @ F + 1.3) * math.cos(3.7 * d @ S + 0.4)
        return ("ground", A if k > 0.45 else B if k < -0.45 else W.BLUE, (i + 2 * h) % 4 == 0 and d @ UP < 0.6, 0)
    ground(w, rise, 45, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tree(w)
    standing(w)
    leaves(w)
    below(w)
    stones(w)
    country(w)
    core(w)
    air.fill(w, "tree", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="sheep")
    land.first(w, "man", "horn", "tea", "leg", "goat", "umbrella", "rug", "bough", "leaf", "stone", "ground", "core")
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
    "whole": look(F * 640 + S * 520 + UP * 760, UP * 680, 104, UP),
    "up": look(UP * 600 + F * 150 - S * 60, UP * 860 - F * 60, 104, F),
    "among": look(UP * 900 + F * 400 + S * 90, UP * 860 + F * 60, 104, UP),
    "man": look(spot(5.35, 0.75) * 640, UP * 690, 104, UP),
    "low": look(spot(2.4, 1.0) * 580, UP * 660, 104, UP),
    "far": look(-F * 840 - S * 560 + UP * 480, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Nest", "membrane": "Cactushotel", "cytoplasm": ("Windfalls", "even"), "sky": "Savanna"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spirobranchus", "Charge", 4), ("Meleagris", "Mass", 4), ("Helix", "Time", 4), ("Ichneumon", "Space", 4), ("LeafInsect", "Space", 4))]
HIVES = []
