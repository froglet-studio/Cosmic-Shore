"""A bookshop in an old theatre, with books in all the boxes and a café on the stage.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shushinthegods"
SEED = 4314
NAME = "Nobody Has Asked for the Stage Back"
DESCRIPTION = "They used to do operas in here. Then they did films, and then nothing, and then somebody moved in with four hundred thousand books. The books go all the way round the balconies, up to the top where the cheap seats were, and the ceiling is still painted with angels. You can sit in the royal box with a detective story and nobody will say anything. On the stage, behind the red curtain, a man is eating a cake. Fly in over the counter, round the first balcony along the backs of the books, up to the painted ceiling, and down on to the stage"
ORIGIN = {
    "maker": "an opera house, and then somebody with a lot of boxes",
    "today": "four hundred thousand books and nobody singing",
    "needs": "a detective story in the royal box",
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


WIDE = 322.0
GAP = 0.62


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + 6 + 14 * smooth(1.4, 2.0, q) * (1 + math.sin(4 * math.atan2(d @ S, d @ F) + 3 * q))


def seat(a, r, y):
    # the stage is at nothing, and you go round from there
    o = F * math.cos(a) + S * math.sin(a)
    return UP * (R + 12 + y) + o * r, o, np.cross(UP, o)


def hall(w):
    for k in range(4):                                            # the last is where the cheap seats were
        y0 = 118 * k
        n = 26
        for i in range(n):
            a = GAP + (math.tau - 2 * GAP) * (i + 0.5) / n
            p, o, t = seat(a, WIDE + 22, y0 + 58)
            long = (math.tau - 2 * GAP) * WIDE / n
            door = k == 0 and abs(a - math.pi) < 0.17
            if door:
                continue
            w.part = "case"
            for h in range(3):
                w.plate(p - o * 13 + UP * (38 * h - 46), UP, t, (32, 6, long * 0.97), B)
            w.plate(p + o * 9, o, UP, (long * 0.97, 8, 112), B)
            w.part = "book"
            for h in range(2):
                m = 7
                for j in range(m):
                    if (5 * i + 3 * j + 7 * h + k) % 17 == 0:     # somebody has got that one
                        continue
                    tall = 25 + 6 * ((3 * i + 5 * j + h) % 3) / 2
                    w.plate(p - o * 15 + t * long * ((j + 0.5) / m - 0.5) * 0.94 + UP * (38 * h - 42 + tall / 2), o, UP, (long / m * 0.80, 17, tall), (A, C, A, W.BLUE)[(i + k + (j == 3)) % 4])
        if k:
            for i in range(n):
                a = GAP + (math.tau - 2 * GAP) * (i + 0.5) / n
                w.part = "balcony"
                p, o, t = seat(a, WIDE - 38, y0 - 4)
                w.plate(p, UP, o, (WIDE * 0.86 * (math.tau - 2 * GAP) / n * 0.95, 8, 66), W.BLUE)
                w.part = "front"
                p, o, t = seat(a, WIDE - 76, y0 + 10)
                w.plate(p, W.unit(o + UP * 0.2), t, (34, 9, (WIDE - 76) * (math.tau - 2 * GAP) / n * 0.95), C)
                if i % 2:
                    w.part = "lamp"
                    w.plate(p - o * 14 + UP * 2, o, UP, (11, 9, 15), W.BLUE)
                if (i * 5 + k) % 3 == 0:
                    q, o, t = seat(a, WIDE - 40, y0 + 2)
                    person(w, q, UP, o if (i + k) % 2 else -o, (A, W.BLUE, B)[(i + k) % 3], (C, B, A)[i % 3], (1.8, 1.8) if (i + k) % 2 else (1.3, 1.3), 0.74)
                    if (i + k) % 2 == 0:
                        w.part = "open"
                        for g in (-1, 1):
                            w.plate(q - o * 26 + UP * 56 + t * 9 * g, W.unit(UP + o * 0.6 - t * g * 0.3), t, (20, 4, 15), W.BLUE)


def ceiling(w):
    # still painted with angels
    w.part = "ceiling"
    for r in range(6):
        rad = 40 + 54 * r
        y = 566 - 17 * (r / 2.4) ** 2.2
        n = max(8, int(math.tau * rad / 56))
        for i in range(n):
            p, o, t = seat(math.tau * (i + 0.5 * (r % 2)) / n, rad, y)
            w.plate(p, W.unit(UP + o * 0.10 * r), t, (51, 9, math.tau * rad / n * 0.95), C if r in (1, 5) else W.BLUE if r == 0 else A)
    for i in range(7):
        a = math.tau * i / 7 + 0.2
        p, o, t = seat(a, 190, 526)
        w.part = "angel"
        w.plate(p, UP, W.unit(t + o * 0.3), (24, 8, 62), B)
        w.plate(p + t * 44 + o * 13, UP, t, (22, 9, 22), C)
        for g in (-1, 1):
            for k in range(3):
                v = W.unit(o * g - t * (0.3 + 0.35 * k))
                w.plate(p + t * (14 - 10 * k) + v * 40, UP, v, (13, 6, 58 - 9 * k), C)
    w.part = "chain"
    c = UP * (R + 12)
    for h in range(4):
        w.plate(c + UP * (440 + 28 * h), F, UP, (7, 7, 25), W.BLUE)
    w.part = "chandelier"
    for k, (r, y) in enumerate(((74, 402), (48, 372), (22, 346))):
        hoop(w, c + UP * y, UP, F, r, 7, 11, 18 - 4 * k, (C,))
        for i in range(12 - 3 * k):
            p, o, t = seat(math.tau * i / (12 - 3 * k), r + 3, y + 18)
            w.plate(p, o, UP, (7, 7, 20), W.BLUE)


def stage(w):
    c = UP * (R + 12) + F * (WIDE + 46)
    w.part = "board"
    for i in range(5):
        for j in range(8):
            w.plate(c + F * (34 * i - 90) + S * (50 * j - 175) + UP * 34, UP, F, (47, 12, 32), W.BLUE if j % 2 else B)
    w.part = "curtain"
    for g in (-1, 1):
        for i in range(6):
            for h in range(5):
                y = 78 + 62 * h
                x = 196 - 17 * i + (12 * i * math.sin(math.pi * min(1, h / 3)) if h else 6 * i)
                w.plate(c - F * (20 - 8 * (i % 2)) + S * g * x + UP * y, W.unit(F + S * 0.5 * (1 if i % 2 else -1)), UP, (18, 9, 59), C)
    for i in range(11):
        w.plate(c - F * 30 + S * (37 * i - 185) + UP * (404 + 12 * abs(math.sin(1.57 * i))), F, UP, (34, 9, 62), C)
    w.part = "arch"
    for i in range(12):
        w.plate(c - F * 44 + S * (36 * i - 198) + UP * 456, F, S, (30, 13, 34), W.BLUE if i % 2 else C)
    w.part = "table"
    for k in range(5):
        p = c + F * (34 * (k % 2) + 8) + S * (72 * k - 144) + UP * 40
        hoop(w, p + UP * 34, UP, F, 11, 24, 5, 6, (W.BLUE,), 1.4)
        w.plate(p + UP * 15, F, UP, (7, 7, 29), W.BLUE)
        w.part = "cake"
        w.plate(p + UP * 45, UP, F, (14, 11, 14), A)
        for g in (-1, 1):
            person(w, p + S * 27 * g - UP * 4, UP, -S * g, (A, B)[k % 2], (W.BLUE, C)[(k + g) % 2], (1.4, 1.0), 0.70)
        w.part = "table"


def stalls(w):
    w.part = "floor"
    for r in range(6):
        rad = 28 + 54 * r
        n = max(5, int(math.tau * rad / 62))
        for i in range(n):
            p, o, t = seat(math.tau * i / n, rad, -2)
            w.plate(p, UP, t, (51, 9, math.tau * rad / n * 0.95), C if r % 2 else W.BLUE)
    for r, n in ((118, 7), (196, 11)):
        for i in range(n):
            a = 0.75 + (math.tau - 1.5) * (i + 0.5) / n
            if abs(a - math.pi) < 0.22:
                continue
            p, o, t = seat(a, r, 6)
            w.part = "case"
            for h in range(3):
                w.plate(p + UP * (4 + 27 * h), UP, t, (30, 5, 56), B)
            w.part = "book"
            for h in range(2):
                for j in range(6):
                    for g in (-1, 1):
                        w.plate(p + UP * (18 + 27 * h) + t * (9 * j - 22) + o * 8 * g, o, UP, (7, 13, 19 + 2 * (j % 2)), (A, C)[(i + h) % 2])
    for i in range(24):
        a = 2.399963 * i
        r = 62 + 200 * ((i * 0.618) % 1)
        if abs(r - 118) < 30 or abs(r - 196) < 30:
            continue
        p, o, t = seat(a, r, 4)
        person(w, p, UP, W.unit(o * math.cos(i) + t * math.sin(i)), (W.BLUE, A, B)[i % 3], (C, A)[i % 2], (1.4, 1.4) if i % 2 else (0.4, 2.0), 0.80)


def outside(w):
    w.part = "wall"
    n = 22
    for k in range(4):
        for i in range(n):
            a = GAP + (math.tau - 2 * GAP) * (i + 0.5) / n
            if k == 0 and abs(a - math.pi) < 0.2:
                continue
            p, o, t = seat(a, WIDE + 56, 118 * k + 40)
            w.plate(p, o, UP, ((math.tau - 2 * GAP) * (WIDE + 56) / n * 0.95, 12, 113), C if i % 3 == 0 else W.BLUE)
    for k in range(4):
        for j in range(6):
            w.plate(UP * (R + 52 + 118 * k) + F * (WIDE + 142) + S * (70 * j - 175), F, UP, (66, 12, 113), C if j % 3 == 0 else W.BLUE)
    made = []
    k = 0
    for i in range(420):
        d = spot(2.399963 * i, math.acos(0.42 - 1.40 * (i + 0.5) / 420))
        if math.acos(max(-1.0, min(1.0, d @ UP))) < 1.24 or any(d @ e > 0.962 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        home(w, d, f, (W.BLUE, B, W.BLUE)[k % 3], (C, A)[k % 2], 1.0, 1 + (k % 3 > 0), C)
        s = np.cross(d, f)
        if k % 2:
            person(w, W.unit(d * R + f * 74) * (rise(W.unit(d * R + f * 74)) + 3), W.unit(d * R + f * 74), W.unit(s + f * 0.2), (A, C)[k % 4 // 2], B, (0.5, 0.8), 0.86)


def street(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        return ("street", (B if q < 1.5 else A) if (i + h) % 2 else W.BLUE, (i + 2 * h) % 3 == 0 and q > 1.0, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hall(w)
    stalls(w)
    stage(w)
    ceiling(w)
    outside(w)
    street(w)
    core(w)
    air.fill(w, "chair", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="book")
    land.first(w, "hat", "head", "arm", "man", "open", "cake", "lamp", "book", "chain", "chandelier", "angel", "table", "case", "front", "balcony", "curtain", "arch", "board", "ceiling", "floor", "window", "wall", "house", "roof", "street", "core")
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
    "whole": look(-F * 760 + S * 640 + UP * 940, UP * 560, 104, UP),
    "in": look(seat(math.pi, 250, 190)[0], seat(0.0, 330, 200)[0], 104, UP),
    "angels": look(seat(2.4, 190, 130)[0], seat(-0.6, 120, 560)[0], 104, UP),
    "stage": look(seat(0.35, 60, 250)[0], seat(math.pi - 0.3, 330, 180)[0], 104, UP),
    "floor": look(seat(2.75, 262, 62)[0], seat(0.0, 340, 150)[0], 104, UP),
    "far": look(F * 860 - S * 420 + UP * 640, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Books", "membrane": "Script", "cytoplasm": ("Reading", "even"), "sky": "Notfinished"}
FLORA = [
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Grapevine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Enhydra", "Mass", 4), ("Thunnus", "Charge", 4), ("Hammerhead", "Space", 2), ("Scallop", "Time", 4), ("Torpedo", "Space", 4))]
HIVES = []
