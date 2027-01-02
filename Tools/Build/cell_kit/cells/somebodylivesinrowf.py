"""An old stone arena with a whole town built inside it, houses on the seats and a church where the lions came out.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "somebodylivesinrowf"
SEED = 4307
NAME = "Somebody Lives in Row F"
DESCRIPTION = "When the last show was over nobody took it down, and it had very good walls. So people moved in. There are two hundred houses inside it now, up the seats in rows with washing hung from arch to arch, a church where the lions used to come out, and a square in the middle where the sand was with a fountain and three old men on a bench. Row F gets the sun in the afternoon. If you want the baker you go in at gate nineteen. Fly round the outside past all the arches, over the top edge into the middle, and up the rows between the chimneys"
ORIGIN = {
    "maker": "a show that finished",
    "today": "arches, and nobody to take them down",
    "needs": "a key to gate nineteen",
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


ROWS = (0.40, 0.55, 0.70, 0.85)
RIM = 1.00


def ang(d):
    # it is not quite round
    a = math.atan2(d @ S, d @ F)
    return math.acos(max(-1.0, min(1.0, d @ UP))) * (1 + 0.07 * math.cos(2 * a))


def back(a, q):
    return q / (1 + 0.07 * math.cos(2 * a))


def rise(d):
    q = ang(d)
    if q < 0.31:
        return R + 6
    if q < RIM - 0.03:
        return R + 26 + 38 * math.floor((q - 0.31) / 0.15)
    return R + 6 + 10 * smooth(1.4, 2.0, q) * (1 + math.sin(5 * math.atan2(d @ S, d @ F) + 2 * q))


def arches(w):
    n = 38
    for i in range(n):
        a = math.tau * i / n
        full = 3 if math.cos(a - 0.6) > -0.45 else 2 if math.cos(a - 0.6) > -0.8 else 1
        for h in range(full):
            q = back(a, RIM + 0.05 - 0.004 * h)
            p, b = spot(a, q), spot(a + math.pi / n, back(a + math.pi / n, RIM + 0.05))
            o = turned(p, UP)
            t = np.cross(p, o)
            y = R + 6 + 84 * h
            w.part = "pier"
            w.plate(p * (y + 34), o, p, (24, 30, 64), B if h != 1 else C)
            o2 = turned(b, UP)
            t2 = np.cross(b, o2)
            wide = math.tau * (R + 40 + 84 * h) * math.sin(RIM) / n
            w.part = "arch"
            for g in (-1, 1):
                w.plate(b * (y + 62) + t2 * g * wide * 0.27, o2, W.unit(t2 - b * g * 0.75), (15, 28, wide * 0.40), C if h != 1 else B)
            w.plate(b * (y + 77), o2, t2, (13, 34, wide * 0.97), W.BLUE)
            if h and (i + h) % 4 == 0:                            # somebody's washing
                for j in range(4):
                    w.part = "washing"
                    w.plate(b * (y + 38) + t2 * (11 * j - 16) + o2 * -12, o2, b, (9, 4, 26 - 5 * (j % 2)), (A, C, W.BLUE)[(i + j) % 3])


def house(w, a, q, n):
    d = spot(a, back(a, q))
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (rise(d) + 3)
    tall_ = 1 + (n * 7 % 3 != 0)
    hue = (W.BLUE, C, B, W.BLUE, A)[n * 3 % 5]
    k = 0.80
    high = 44 * tall_
    w.part = "window"
    for h in range(tall_):
        for g in (-1, 1):
            w.plate(c + (f * 32 + s * g * 17 + d * (25 + 42 * h)) * k, f, d, (14 * k, 5 * k, 20 * k), A if hue != A else C)
    w.part = "house"
    for g in (-1, 1):
        w.plate(c + (f * g * 25 + d * high / 2) * k, f, d, (72 * k, 8 * k, high * 0.96 * k), hue)
        w.plate(c + (s * g * 34 + d * high / 2) * k, s, d, (40 * k, 8 * k, high * 0.96 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 18 + d * (high + 11)) * k, W.unit(d + f * g * 0.55), s, (44 * k, 8 * k, 80 * k), C if hue != C else B)
    w.part = "chimney"
    if n % 3 == 0:
        w.plate(c + (s * 20 + d * (high + 34)) * k, d, f, (13 * k, 36 * k, 13 * k), W.BLUE)
        for j in range(3):
            w.plate(c + (s * (20 + 7 * j) + d * (high + 62 + 19 * j)) * k, W.unit(d + f * math.sin(j)), s, (12 + 5 * j, 8, 13 + 5 * j), W.BLUE)


def town(w):
    n = 0
    for r, q in enumerate(ROWS):
        m = round(math.tau * math.sin(q) * (R + 30 + 38 * r) / 74)
        for i in range(m):
            a = math.tau * (i + 0.5 * (r % 2)) / m
            n += 1
            if r == 0 and abs(math.atan2(math.sin(a - math.pi), math.cos(a - math.pi))) < 0.62:
                continue
            if (i + 2 * r) % 7 == 3:                              # that is how you get up
                d = spot(a, back(a, q))
                f = turned(d, UP)
                w.part = "stair"
                for h in range(4):
                    e = W.unit(d * R + f * (24 - 17 * h))
                    w.plate(e * (rise(d) + 4 + 10 * h), e, np.cross(e, f), (16, 10, 44), W.BLUE)
                person(w, d * (rise(d) + 28), d, -f if i % 2 else f, (B, A, C)[i % 3], W.BLUE, (0.5, 1.2), 0.72)
                continue
            house(w, a, q, n)


def square(w):
    # where the lions came out
    a = math.pi
    d = spot(a, 0.40)
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (R + 8)
    w.part = "church"
    for g in (-1, 1):
        for j in range(3):
            w.plate(c + s * g * 36 + f * (34 * j - 34) + d * 46, s, d, (32, 10, 90), W.BLUE)
            w.plate(c + s * g * 22 + f * (34 * j - 34) + d * 106, W.unit(d + s * g * 0.8), f, (56, 9, 33), C)
    w.plate(c + f * 54 + d * 46 + s * 24, f, d, (22, 10, 90), W.BLUE)
    w.plate(c + f * 54 + d * 46 - s * 24, f, d, (22, 10, 90), W.BLUE)
    w.plate(c + f * 54 + d * 74, f, s, (32, 10, 24), W.BLUE)
    w.part = "bell"
    for h in range(5):
        hoop(w, c - f * 62 + s * 44 + d * (24 + 42 * h), d, f, 20, 4, 41, 9, (B,) if h != 4 else (C,))
    hoop(w, c - f * 62 + s * 44 + d * 226, d, f, 14, 4, 36, 8, (C,), 0.9)
    w.part = "fountain"
    c = UP * (R + 9)
    hoop(w, c + UP * 12, UP, F, 50, 12, 24, 9, (W.BLUE,))
    hoop(w, c + UP * 46, UP, F, 13, 6, 66, 8, (W.BLUE,))
    hoop(w, c + UP * 84, UP, F, 27, 9, 20, 7, (C,), -0.9)
    w.part = "water"
    for i in range(14):
        a = math.tau * i / 14
        o = F * math.cos(a) + S * math.sin(a)
        w.plate(c + UP * 112 + o * 14, W.unit(np.cross(UP, o)), W.unit(UP + o * 0.5), (7, 5, 34), A)
        w.plate(c + UP * 78 + o * 39, W.unit(np.cross(UP, o)), W.unit(UP - o * 0.25), (7, 5, 40), A)
    for j, a in enumerate((0.5, 1.9, 2.6, 4.3, 5.4)):
        d = spot(a, 0.215)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 9)
        w.part = "bench"
        w.plate(c + d * 20, d, s, (22, 8, 86), B)
        w.plate(c + d * 38 - f * 13, f, s, (22, 7, 86), B)
        for g in range(3 if j == 0 else 1 + j % 2):               # same three every day
            person(w, c + s * (26 * g - 26) - d * 9 + f * 6, d, f, (W.BLUE, A, C)[g], (C, B, W.BLUE)[g], (0.7, 0.7), 0.82)
    for i in range(9):
        d = spot(0.9 + 0.71 * i, 0.27)
        f = turned(d, spot(0.9 + 0.71 * i + 0.3, 0.27) - d)
        person(w, d * (R + 9), W.unit(d + f * 0.15), f, (A, C, B)[i % 3], (B, W.BLUE)[i % 2], (1.8, 1.0), 0.6)


def country(w):
    made = []
    k = 0
    for i in range(360):
        d = spot(2.399963 * i, math.acos(0.40 - 1.38 * (i + 0.5) / 360))
        if ang(d) < 1.27 or any(d @ e > 0.966 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP + F * math.sin(k))
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 3:
            w.part = "cypress"
            stick(w, c, c + d * 24, 9, 9, C)
            for h, r in enumerate((13, 17, 14, 8)):
                hoop(w, c + d * (34 + 30 * h), d, f, r, 6, 31, 7, (A,), 0.1 * h)
        else:
            w.part = "olive"
            stick(w, c, c + d * 40, 13, 13, C)
            hoop(w, c + d * 54, d, f, 33, 8, 28, 9, (B,), 0.1)
            hoop(w, c + d * 77, d, f, 22, 7, 30, 8, (B,), 0.9)


def ground_(w):
    def paint(d, i, h):
        q = ang(d)
        if q < 0.31:
            return ("sand", C, False, 0)
        if q < RIM:
            return ("row", W.BLUE if int((q - 0.31) / 0.15) % 2 else B, False, 0)
        if q < 1.2:
            return ("road", W.BLUE, False, 0)
        return ("field", (A, W.BLUE, C)[(i + h) % 3], (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    square(w)
    arches(w)
    town(w)
    country(w)
    ground_(w)
    core(w)
    air.fill(w, "pot", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "hat", "head", "arm", "man", "water", "bench", "fountain", "bell", "church", "washing", "arch", "pier", "window", "chimney", "roof", "house", "stair", "cypress", "olive", "sand", "row", "road", "field", "core")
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
    "whole": look(F * 720 + S * 460 + UP * 900, UP * 440, 104, UP),
    "middle": look(spot(0.4, 0.85) * (R + 330), UP * (R + 30) - F * 60, 104, UP),
    "square": look(spot(0.2, 0.26) * (R + 90), spot(3.14, 0.40) * (R + 80), 104, UP),
    "outside": look(spot(0.9, 1.30) * (R + 130), spot(0.35, 1.02) * (R + 130), 104, spot(0.6, 1.1)),
    "row": look(spot(1.7, 0.60) * (R + 190), spot(2.5, 0.66) * (R + 110), 104, UP),
    "far": look(-F * 860 - S * 420 + UP * 720, UP * 240, 104, UP),
}
PARTS = {"nucleus": "Village", "membrane": "Casements", "cytoplasm": ("Kitchengarden", "even"), "sky": "Galleries"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Parthenope", "Mass", 4), ("SpiderCrab", "Space", 4), ("Euprymna", "Charge", 4), ("Torpedo", "Time", 4), ("Zanclus", "Space", 4))]
HIVES = []
