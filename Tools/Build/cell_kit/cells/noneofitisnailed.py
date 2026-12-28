"""An island where all of the roofs are made of seaweed, and they are thicker than the houses.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "noneofitisnailed"
SEED = 4269
NAME = "The Roof Is Mostly Dinner"
DESCRIPTION = "An island where all of the roofs are made of seaweed, and they are thicker than the houses. There were not any trees. The women twisted it into ropes, and it took a hundred of them one day to do one roof, and the men were at sea and came back and said that it was very nice. It does not burn and it does not rot and it goes silver. It weighs as much as six elephants. A sheep got up there in the spring and nobody has had the heart. It looks like something that is asleep with a door in it."
ORIGIN = {
    "maker": "an island with no trees on it",
    "today": "seaweed, twisted, and a hundred women",
    "needs": "one whole day, and something to eat after",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.28], [0.92, 0.10, 0.38])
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


def isle(d):
    x, y, z = d @ F, d @ S, d @ UP
    return (z * 1.5 + 0.55 * math.sin(3.6 * x + 1.4 * y) + 0.5 * math.sin(4.1 * y - 2.2 * z + 0.8) + 0.4 * math.sin(4.4 * z + 3.1 * x + 1.7))


def rise(d):
    v = isle(d)
    if v < 0.1:
        return R - 12
    return R + 4 + 16 * min(1.0, (v - 0.1) * 3)


def house(w, d, f, k, i, big=False):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)

    def at(x, z, h):
        return c + (f * x + s * z + d * h) * k
    w.part = "door"
    w.plate(at(47, 0, 24), f, d, (20 * k, 6 * k, 42 * k), C)
    for m in (-1, 1):
        w.plate(at(47, m * 36, 31), f, d, (15 * k, 6 * k, 18 * k), A)
    w.part = "wall"
    for m in (-1, 1):
        for g in (-1, 1):
            w.plate(at(m * 40, g * 36, 28), f, d, (50 * k, 8 * k, 52 * k), W.BLUE)
        w.plate(at(0, m * 66, 28), s, d, (66 * k, 8 * k, 52 * k), W.BLUE)
        for g in (-60, -20, 20, 60):
            w.plate(at(m * 47, g, 28), f, d, (8 * k, 5 * k, 56 * k), C)
    w.part = "roof"                                               # they are thicker than the houses
    rows = 5
    for m in (-1, 1):
        for r in range(rows):
            y = 50 + 21 * r
            x = 71 - 14.5 * r
            n = 7 if big else 4
            wide = 176 - 5 * r
            for j in range(n):
                z = wide * ((j + 0.5) / n - 0.5) + 3 * math.sin(3 * j + r)
                v = W.unit(f * m * (0.62 + 0.1 * math.sin(j * 2 + r + i)) - d + s * 0.12 * math.sin(4 * j + r))
                p = at(m * x, z, y)
                w.plate(p, np.cross(v, s), v, (wide / n * 0.94 * k, 21 * k, 40 * k), B if (j + r + i) % 3 else W.BLUE)
    for j in range(5 if big else 3):
        n = 5 if big else 3
        w.plate(at(0, 168 * ((j + 0.5) / n - 0.5), 156), d, s, (32 * k, 26 * k, 168 / n * 0.96 * k), B)
    w.part = "fringe"                                             # it looks like something that is asleep
    for m in (-1, 1):
        n = 13 if big else 6
        for j in range(n):
            z = 172 * ((j + 0.5) / n - 0.5)
            w.plate(at(m * 101, z, 24 + 4 * math.sin(5 * j)), W.unit(f * m + d * 0.2), d, (172 / n * 0.62 * k, 8 * k, (24 + 9 * math.sin(3 * j + i)) * k), A if j % 3 == 0 else B)


def roof_day(w):
    d = UP
    f = turned(d, F)
    s = np.cross(d, f)
    house(w, d, f, 1.9, 0, True)
    c = d * (rise(d) + 2)
    p = c + d * 322 + s * 60                                      # nobody has had the heart
    w.part = "sheep"
    for x in (-17, 15):
        w.plate(p + s * x + d * 38, d, s, (36, 32, 29), W.BLUE)
    w.plate(p + s * 41 + d * 50, W.unit(d + s * 0.4), W.unit(s - d * 0.4), (16, 15, 23), A)
    for x in (-18, 17):
        for m in (-1, 1):
            w.plate(p + s * x + f * m * 10 + d * 11, f, d, (7, 7, 20), A)
    for m in (-1, 1):
        for g in (-1, 1):
            a, b = c + f * m * 205 + s * (100 * g), c + f * m * 88 + s * (92 * g) + d * 205
            w.part = "ladder"
            v = W.unit(b - a)
            for e in (-1, 1):
                stick(w, a + s * e * 13, b + s * e * 13, 7, 7, C)
            for j in range(9):
                w.plate(a + (b - a) * (j + 0.7) / 9.6, W.unit(np.cross(v, s)), s, (7, 6, 24), C)
            person(w, a + (b - a) * 0.52 - v * 8 + W.unit(f * m + d * 0.4) * 16, W.unit(v + d), -f * m, A, C, (2.5, 2.3), 0.82)
    for i in range(22):                                           # a hundred of them, one day
        a = math.tau * i / 22
        e = spot(a, 0.58 + 0.05 * (i % 2))
        if min(abs(a - g) for g in (0, math.pi, math.tau)) < 0.22:
            continue
        person(w, e * (rise(e) + 4), e, turned(e, UP), (A, C, W.BLUE)[i % 3], (C, W.BLUE, A)[i % 3], (1.5, 1.5), 0.95)
        g = spot(a + math.tau / 44, 0.56)
        t = turned(g, spot(a + 0.4, 0.56) - g)
        w.part = "rope"
        for j in range(3):
            w.plate(g * (rise(g) + 62) + t * (24 * j - 24) - g * 9 * (j == 1), g, t, (15, 14, 23), B)


def village(w):
    made = [UP]
    for i in range(420):
        z = 0.97 - 1.9 * (i + 0.5) / 420
        a = 2.399963 * i
        d = spot(a, math.acos(max(-1.0, min(1.0, z))))
        v = isle(d)
        if v < 0.32 or z > 0.72:
            continue
        if any(d @ e > (0.905 if e is UP else 0.915) for e in made):
            continue
        made.append(d)
        n = len(made)
        house(w, d, turned(d, UP + F * math.sin(n) + S * math.cos(2 * n)), 0.80 + 0.06 * (n % 3), n)
    n = 0
    for i in range(260):
        z = 0.80 - 1.72 * (i + 0.5) / 260
        a = 2.399963 * i + 0.9
        d = spot(a, math.acos(z))
        v = isle(d)
        if not 0.20 < v < 0.62 or any(d @ e > 0.955 for e in made):
            continue
        made.append(d)
        n += 1
        f = turned(d, UP + S * 0.3)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        w.part = "rack"                                           # and it goes silver
        for m in (-1, 1):
            w.plate(c + s * m * 52 + d * 40, f, d, (8, 8, 78), C)
        w.plate(c + d * 80, d, s, (8, 8, 118), C)
        for j in range(5):
            w.plate(c + s * (21 * j - 42) + d * 46, f, d, (16, 9, 54 - 6 * (j % 2)), B if j % 2 else W.BLUE)


def boats(w):
    n = 0
    for i in range(130):
        z = 0.72 - 1.66 * (i + 0.5) / 130
        a = 2.399963 * i + 2.0
        d = spot(a, math.acos(z))
        if isle(d) > -0.42 or i % 5:
            continue
        n += 1
        f = turned(d, np.cross(d, UP) + UP * 0.2)
        s = np.cross(d, f)
        c = d * (R - 6)
        w.part = "boat"
        for j in range(4):
            w.plate(c + f * (34 * j - 51) + d * 15, d, f, ((26, 40, 38, 20)[j], 20, 32), C)
        w.plate(c + d * 84, f, d, (8, 8, 116), C)
        for h in range(3):
            w.plate(c + d * (54 + 32 * h) - f * 26, s, d, (52 - 13 * h, 6, 30), W.BLUE if h % 2 else C)


def sea(w):
    def paint(d, i, h):
        v = isle(d)
        if v < 0.1:
            g = math.sin(11 * (d @ F) + 7 * (d @ S) + 3 * math.sin(5 * d @ UP))
            return ("sea", A if g > 0.0 else W.BLUE, False, 0)
        if v < 0.24:
            return ("shore", W.BLUE, False, 0)
        return ("grass", C if (i + 2 * h) % 3 == 0 else W.BLUE, (i + 2 * h) % 2 == 0 and d @ UP < 0.7, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    roof_day(w)
    village(w)
    boats(w)
    sea(w)
    core(w)
    air.fill(w, "mushroom", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="house")
    land.first(w, "man", "hat", "rope", "sheep", "ladder", "door", "wall", "roof", "fringe", "rack", "boat", "shore", "grass", "sea", "core")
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
    "whole": look(F * 640 + S * 480 + UP * 940, UP * 560, 104, UP),
    "door": look(F * 390 + S * 60 + UP * 560, UP * 580, 104, UP),
    "sheep": look(S * 250 - F * 210 + UP * 980, UP * 780 + S * 40, 104, UP),
    "eaves": look(F * 250 + S * 330 + UP * 610, F * 170 - S * 200 + UP * 590, 104, UP),
    "village": look(spot(0.9, 1.0) * (R + 300), spot(1.2, 1.7) * (R + 30), 104, spot(1.0, 1.3)),
    "far": look(-F * 900 + S * 420 + UP * 400, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Village", "membrane": "Upperiscope", "cytoplasm": ("Eelgrass", "streams"), "sky": "Fromtheroof"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Charge", 4), ("Goose", "Mass", 3), ("Porpita", "Time", 4), ("Haliclystus", "Space", 4), ("SpanishDancer", "Mass", 4))]
HIVES = []
