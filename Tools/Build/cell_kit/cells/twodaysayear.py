"""A mountain with a hole right through it, and one morning when the sun comes through the hole on to a church tower.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twodaysayear"
SEED = 4310
NAME = "Two Mornings a Year, if It Is Not Cloudy"
DESCRIPTION = "There is a hole in the mountain. It goes straight through near the top, and it is as big as a house, and nobody knows how it got there, although there is a story about a giant and a stick. Twice a year the sun comes up exactly behind it, and one beam comes through over the valley and lands on the church tower for two minutes and no longer. The whole village is standing in the churchyard with coffee. Last year there was a cloud. Fly up the beam of light from the tower to the mountain, through the hole to the other side, and back over the heads of everybody waiting"
ORIGIN = {
    "maker": "a giant with a stick, or possibly water",
    "today": "one hole, one tower, and the sun in the right place",
    "needs": "a morning without a cloud",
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


M = W.unit(F * math.sin(0.92) + UP * math.cos(0.92))
HOLE = 268.0
ROUND = 66.0


def ang(d):
    return math.acos(max(-1.0, min(1.0, d @ UP)))


def rise(d):
    q = ang(d)
    a = math.atan2(d @ S, d @ F)
    r = 118 * math.exp(-(((q - 1.02) / 0.23) ** 2)) * (0.72 + 0.28 * math.sin(5 * a + 1.2))
    m = 172 * math.exp(-((math.acos(max(-1.0, min(1.0, d @ M))) / 0.32) ** 2))
    return R + 5 + max(r, m) + 20 * smooth(1.6, 2.2, q) * (1 + math.sin(4 * a + 2 * q))


TOWER = UP * (R + 172)
EYE = M * (R + HOLE)
AXIS = W.unit(EYE - TOWER)                                       # where the light goes
SIDE = W.unit(np.cross(M, AXIS))
HIGHER = W.unit(np.cross(AXIS, SIDE))
HIGHER = HIGHER if HIGHER @ M > 0 else -HIGHER


def mountain(w):
    step = 43
    for i in range(-8, 9):
        for j in range(-5, 6):
            x, y = step * (i + 0.5 * (j % 2)), step * j
            top = 206 - 0.78 * abs(x - 18) + 22 * math.sin(0.045 * x + 1)
            if y > top or math.hypot(x, y) < ROUND + 19:
                continue
            for g in (-1, 1):
                thick = 50 + 0.20 * (top - y)
                p = EYE + SIDE * x + HIGHER * y + AXIS * g * thick
                if float(np.linalg.norm(p)) < rise(W.unit(p)) + 4:
                    continue
                w.part = "rock"
                lean = 0.35 + 0.15 * math.sin(3 * i + 2 * j)
                w.plate(p, W.unit(AXIS * g + HIGHER * lean + SIDE * 0.25 * math.sin(2 * i + j)), W.unit(HIGHER - AXIS * g * lean), (step * 0.93, 15, step * 0.98), W.BLUE if y > top - 62 or (i + j) % 5 == 0 else B)
    w.part = "hole"
    for i in range(14):
        a = math.tau * i / 14
        o = SIDE * math.cos(a) + HIGHER * math.sin(a)
        for g in (-1, 0, 1):
            w.plate(EYE + o * (ROUND + 7) + AXIS * 33 * g, o, AXIS, (math.tau * ROUND / 14 * 0.98, 12, 31), C if (i + g) % 2 else B)


def beam(w):
    # two minutes, and no longer
    long = float(np.linalg.norm(EYE - TOWER))
    for i in range(12):
        a = math.tau * i / 12
        o = SIDE * math.cos(a) + HIGHER * math.sin(a)
        for j in range(15):
            x = -0.92 + 1.86 * j / 14
            q = TOWER + AXIS * long * (1 + x) + o * (26 + (ROUND - 30) * min(1.0, 1 + x) + max(0, x) * 60)
            if float(np.linalg.norm(q)) > 1130 or (i + j) % 2 or (x > -0.95 and abs(x) < 0.16):
                continue
            w.part = "light"
            w.plate(q, o, AXIS, (11, 5, long * 0.115), C)


def church(w):
    c = UP * (R + 4)
    f, s = -F, -S
    w.part = "tower"
    for h in range(4):
        for g in (-1, 1):
            w.plate(c + F * 24 * g + UP * (22 + 44 * h), F, UP, (54, 9, 42), C if g > 0 else W.BLUE)
            w.plate(c + S * 26 * g + UP * (22 + 44 * h), S, UP, (40, 9, 42), C if h > 1 else W.BLUE)
    w.part = "spire"
    for h in range(4):
        hoop(w, c + UP * (190 + 30 * h), UP, F, 27 - 7 * h, 6, 33, 8, (C,), 0.23)
    w.part = "nave"
    for j in range(3):
        for g in (-1, 1):
            w.plate(c - F * (56 + 42 * j) + S * 42 * g + UP * 34, S, UP, (39, 9, 66), W.BLUE)
            w.plate(c - F * (56 + 42 * j) + S * 25 * g + UP * 86, W.unit(UP + S * g * 0.9), F, (62, 9, 40), B)
    w.plate(c - F * 164 + UP * 40, F, UP, (74, 9, 78), W.BLUE)


def waiting(w):
    n = 0
    for i in range(150):                                          # with coffee
        a = 2.399963 * i
        q = 0.16 + 0.030 * math.sqrt(i) 
        d = spot(a, q)
        if abs(d @ S) < 0.13 and d @ F < 0.06 or abs(d @ S) < 0.05 and d @ F < 0.2 or q > 0.50:
            continue
        n += 1
        f = turned(d, M)
        c = d * (rise(d) + 3)
        if n % 6 == 0:
            w.part = "grave"
            w.plate(c + d * 18, f, d, (25, 9, 36), W.BLUE)
            continue
        z = 0.92 if n % 5 else 0.58
        person(w, c, W.unit(d - f * 0.12), f, (A, B, A, W.BLUE)[n % 4], (W.BLUE, A, C)[n % 3], (1.6, 0.4) if n % 3 else (2.5, 0.4), z)
        w.part = "cup"
        w.plate(c + (d * 72 + f * 22 + np.cross(d, f) * 22) * z, d, f, (10, 12, 10), C)
    for i in range(23):
        a = math.tau * i / 23 + 0.05
        q = 0.60 + 0.05 * (i % 2)
        d = spot(a, q)
        if d @ M > math.cos(0.36):
            continue
        home(w, d, turned(d, UP), (B, W.BLUE, A)[i % 3], C if i % 3 else B, 0.88, 1 + i % 2, C if i % 3 == 0 else A)


def beyond(w):
    made = []
    k = 0
    for i in range(460):
        d = spot(2.399963 * i, math.acos(0.74 - 1.72 * (i + 0.5) / 460))
        q = ang(d)
        if d @ M > math.cos(0.42) or rise(d) > R + 96 and k % 2 or any(d @ e > 0.972 for e in made):
            k += rise(d) > R + 96
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if q > 1.6 and k % 7 == 0:
            home(w, d, f, W.BLUE, C, 0.9, 1, C)
            continue
        w.part = "tree"
        stick(w, c, c + d * 28, 10, 10, C)
        for h in range(3):
            hoop(w, c + d * (38 + 27 * h), d, f, 29 - 8 * h, 7, 31, 8, (A,), 0.75)


def country(w):
    def paint(d, i, h):
        y = rise(d) - R
        q = ang(d)
        if y > 98:
            return ("snow", C if d @ F < 0.25 else W.BLUE, False, 0)
        if y > 44:
            return ("slope", C if d @ F < 0.25 else B, False, 0)
        if q < 0.7:
            return ("yard", W.BLUE if (i + h) % 2 else A, False, 0)
        return ("meadow", (C if q > 1.75 else A) if (i + 2 * h) % 3 else B if q > 1.2 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    church(w)
    waiting(w)
    mountain(w)
    beam(w)
    beyond(w)
    country(w)
    core(w)
    air.fill(w, "star", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "cup", "hat", "head", "arm", "man", "light", "spire", "tower", "nave", "grave", "hole", "rock", "window", "house", "roof", "tree", "snow", "slope", "yard", "meadow", "core")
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
    "whole": look(S * 960 + F * 220 + UP * 760, UP * 420 + F * 260, 104, UP),
    "light": look(UP * (R + 330) - F * 230 + S * 130, EYE, 104, UP),
    "hole": look(EYE - AXIS * 230 + HIGHER * 14, EYE + AXIS * 60, 104, HIGHER),
    "back": look(EYE + AXIS * 150 - HIGHER * 6, TOWER, 104, HIGHER),
    "yard": look(spot(3.0, 0.62) * (R + 260), UP * (R + 130) + F * 60, 104, UP),
    "far": look(-F * 760 + S * 760 + UP * 660, UP * 280, 104, UP),
}
PARTS = {"nucleus": "Armillary", "membrane": "Skimountain", "cytoplasm": ("Airlift", "layers"), "sky": "Sierra"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Groundsel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Charge", 4), ("Bactrianus", "Mass", 2), ("Heloderma", "Space", 4), ("Vinegaroon", "Time", 4), ("Deathstalker", "Space", 4))]
HIVES = []
