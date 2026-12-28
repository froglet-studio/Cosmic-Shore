"""A village on top of a cliff, and the children coming home from school up seventeen ladders tied to the rock.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindthegapinthecliff"
SEED = 4308
NAME = "Only Two More Ladders"
DESCRIPTION = "The school is at the bottom and home is at the top, and in between there is half a mile of cliff with seventeen ladders tied on to it with whatever there was. There are fifteen children, so there are three grown-ups, one in front, one in the middle and one behind to catch the shoes. Nobody looks down except the smallest, who is counting goats. It takes them two hours. At the top there are maize fields, dogs, and soup. Fly up the cliff beside the ladders, past the line of satchels, and out over the edge into the fields where everybody is waiting"
ORIGIN = {
    "maker": "a school at the bottom and a village at the top",
    "today": "wood, rope, and whatever there was",
    "needs": "fifteen children who are not looking down",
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


EDGE = 0.66
HIGH = 420.0


def ang(d):
    return math.acos(max(-1.0, min(1.0, d @ UP)))


def lip(a):
    return EDGE + 0.035 * math.sin(5 * a + 1) + 0.02 * math.sin(11 * a)


def rise(d):
    q = ang(d)
    a = math.atan2(d @ S, d @ F)
    if q < lip(a):
        return R + HIGH + 10 * math.sin(4 * a) * smooth(0.1, 0.5, q)
    if abs(q - 1.22 - 0.10 * math.sin(3 * a)) < 0.12:
        return R + 4
    return R + 12 + 40 * smooth(lip(a) + 0.12, lip(a) + 0.01, q) + 34 * smooth(1.5, 2.1, q) * (1 + math.sin(4 * a + 2 * q))


def cliff(w):
    n = 46
    for h in range(9):
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            q = lip(a) + 0.012 * math.sin(7 * a + 2 * h)
            d = spot(a, q)
            o = turned(d, d - UP * (d @ UP))
            t = np.cross(d, o)
            y = R + 20 + HIGH / 9 * (h + 0.5) - 14
            w.part = "cliff"
            w.plate(d * y, W.unit(o + t * 0.18 * math.sin(3 * i + h) + d * 0.12 * math.sin(2 * i)), d, (math.tau * y * math.sin(q) / n * 0.94, 17, HIGH / 9 * 0.92), W.BLUE if (h * 3 + i) % 7 == 0 else B)


def way(i):
    # seventeen of them, and there and back again across the rock
    k = i % 6
    row = i // 6
    x = (k if row % 2 == 0 else 5 - k) - 2.5
    return -0.02 + 0.115 * x, 24 + (HIGH - 24) * i / 17


def face(a, h, out=0.0):
    q = lip(a)
    d = spot(a, q)
    o = turned(d, d - UP * (d @ UP))
    return d * (R + h) + o * (15 + out), d, o


def ladders(w):
    for i in range(17):
        a, h = way(i)
        p, d, o = face(a, h, 8)
        t = np.cross(d, o)
        long = 52
        w.part = "ladder"
        for g in (-1, 1):
            w.plate(p + t * 15 * g + d * long / 2, o, d, (7, 7, long), C)
        for j in range(4):
            w.plate(p + d * (8 + 13 * j), o, t, (6, 6, 25), C)
        w.part = "ledge"
        w.plate(p - d * 7 + o * 8, d, t, (30, 9, 58), W.BLUE)
        big = i in (0, 8, 16)                                     # one of them is there to catch the shoes
        z = 0.72 if big else 0.52
        person(w, p + d * (6 + 9 * (i % 2)) + o * 20, W.unit(d + o * 0.1), -o, A if big else (A, W.BLUE, A)[i % 3], W.BLUE if big else (C, B)[i % 2], (2.6, 2.1) if i % 2 else (2.1, 2.6), z)
        if not big:
            w.part = "satchel"
            w.plate(p + d * (6 + 9 * (i % 2)) + o * 37 + d * 48 * z, o, d, (22, 9, 24), C if i % 2 else B)


def goats(w):
    for i in range(16):
        a = 0.75 + 5.0 * i / 16
        h = 70 + 290 * ((i * 0.618) % 1)
        p, d, o = face(a, h, 14)
        t = np.cross(d, o) * (1 if i % 2 else -1)
        w.part = "ledge"
        w.plate(p, d, t, (34, 9, 66), W.BLUE)
        w.part = "goat"
        c = p + d * 6 + o * 3
        w.plate(c + d * 26, d, t, (14, 15, 32), C)
        w.plate(c + d * 40 + t * 18, W.unit(d + t * 0.4), t, (10, 11, 18), C)
        for g in (-1, 1):
            stick(w, c + d * 18 + t * 11 * g, c + t * 13 * g, 6, 6, C)
        stick(w, c + d * 46 + t * 14, c + d * 60 + t * 6, 5, 5, C)


def top(w):
    made = []
    k = 0
    for i in range(190):
        a = 2.399963 * i
        q = 0.62 * math.sqrt((i + 0.5) / 190)
        d = spot(a, q)
        b = math.atan2(d @ S, d @ F)
        if q > lip(b) - 0.055:
            continue
        front = abs(math.atan2(math.sin(b), math.cos(b))) < 0.5 and q > 0.38
        f = turned(d, F)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        if front:
            if i % 3 == 0:                                        # soup
                person(w, c, d, f, (B, A, C)[i % 3 - 0 if i % 9 else 1], W.BLUE, (2.6, 0.5), 0.72)
            elif i % 7 == 1:
                w.part = "dog"
                w.plate(c + d * 18, d, f, (13, 13, 30), B)
                w.plate(c + d * 30 + f * 18, d, f, (12, 12, 16), B)
                stick(w, c + d * 24 - f * 15, c + d * 38 - f * 23, 5, 5, B)
            continue
        if i % 5 == 0 and not any(d @ e > 0.982 for e in made):
            made.append(d)
            k += 1
            home(w, d, f, (W.BLUE, C)[k % 2], B, 0.62, 1, A)
            continue
        if any(d @ e > 0.988 for e in made):
            continue
        w.part = "maize"
        for g in range(3):
            v = W.unit(d + (f * math.cos(2.1 * g) + s * math.sin(2.1 * g)) * 0.5)
            w.plate(c + v * 24, W.unit(np.cross(v, d) + f * 0.01), v, (8, 5, 44), A)
        w.plate(c + d * 42, f, d, (9, 9, 20), C)


def valley(w):
    d = spot(0.05, 0.98)                                          # the bell has gone
    f = turned(d, F * 0.2 - UP * -1)
    home(w, d, f, C, A, 1.45, 1, W.BLUE)
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    w.part = "pole"
    stick(w, c + s * 104, c + s * 104 + d * 170, 8, 8, W.BLUE)
    for g in range(2):
        w.plate(c + s * 104 + d * (156 - 20 * g) + f * 34, s, f, (19, 5, 56), (C, A)[g])
    made = [d]
    k = 0
    for i in range(420):
        d = spot(2.399963 * i, math.acos(0.62 - 1.60 * (i + 0.5) / 420))
        q = ang(d)
        a = math.atan2(d @ S, d @ F)
        if q < 0.90 or abs(q - 1.22 - 0.10 * math.sin(3 * a)) < 0.17 or any(d @ e > 0.965 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if k % 5 == 0:
            home(w, d, f, W.BLUE, B, 0.9, 1, C)
        else:
            w.part = "tree"
            stick(w, c, c + d * 40, 12, 12, B)
            hoop(w, c + d * 58, d, f, 32, 8, 38, 9, (A,), 0.15)
            hoop(w, c + d * 88, d, f, 20, 7, 32, 9, (A,), 0.9)


def country(w):
    def paint(d, i, h):
        q = ang(d)
        a = math.atan2(d @ S, d @ F)
        if q < lip(a) + 0.02:
            return ("field", A if (i + h) % 3 else W.BLUE, False, 0)
        if abs(q - 1.22 - 0.10 * math.sin(3 * a)) < 0.12:
            return ("river", A, False, 0)
        return ("valley", C if (i + h) % 2 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 0.9, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ladders(w)
    goats(w)
    top(w)
    cliff(w)
    valley(w)
    country(w)
    core(w)
    air.fill(w, "book", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "satchel", "hat", "head", "arm", "man", "dog", "goat", "ladder", "ledge", "pole", "maize", "window", "house", "roof", "tree", "cliff", "field", "river", "valley", "core")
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
    "whole": look(F * 1060 + S * 340 + UP * 620, UP * 420 + F * 160, 104, UP),
    "cliff": look(face(0.42, 210, 260)[0], face(-0.10, 250, 0)[0], 104, UP),
    "up": look(face(-0.30, 70, 210)[0], face(0.06, 330, 10)[0], 104, UP),
    "top": look(face(0.0, 520, 190)[0], UP * (R + HIGH + 30), 104, UP),
    "goats": look(face(1.7, 330, 230)[0], face(2.3, 220, 0)[0], 104, UP),
    "far": look(-F * 960 + S * 460 + UP * 760, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Ladder", "membrane": "Climbers", "cytoplasm": ("Schoolroom", "even"), "sky": "Highboard"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rootvole", "Time", 3), ("Manis", "Space", 4), ("Haliclystus", "Charge", 4), ("SpanishDancer", "Mass", 4), ("CombJelly", "Mass", 4))]
HIVES = []
