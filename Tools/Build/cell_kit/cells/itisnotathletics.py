"""A field with the hills all round it where somebody very large in a skirt is throwing a tree.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisnotathletics"
SEED = 4249
NAME = "It Is Not How Far, It Is How Straight"
DESCRIPTION = "A field with the hills all round it where somebody very large in a skirt is throwing a tree. It has to go end over end and land pointing away. Next to that there is somebody throwing a stone, and somebody throwing a hammer round and round, and a small girl dancing over two swords, and forty people blowing into bags. All of it is happening at the same time and in the rain, and there is a tent with a cake in it for the best cake."
ORIGIN = {
    "maker": "an argument between two villages about who was stronger",
    "today": "a tree, a stone and a hammer",
    "needs": "a cake, for the best cake",
}
G0 = 456.0
H = W.frame([0.94, 0.26, 0.22], [0.05, 0.94, 0.33])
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


def G(x, z):
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def rise(d):
    # with the hills all round it
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    x = min(1.0, max(0.0, (q - 1.02) / 0.35))
    return R + 2 + x * (70 + 62 * math.sin(4 * d @ F + 5 * d @ S) + 30 * math.sin(9 * d @ S - 6 * d @ UP + 1.0))


def skirted(w, d, f, k, hue, trim, arms, h=6.0):
    s = np.cross(d, f)
    c = d * (R + h)
    person(w, c, d, f, W.BLUE, trim, arms, k)
    w.part = "kilt"
    hoop(w, c + d * 40 * k, d, f, 19 * k, 8, 29 * k, 7, (hue, trim), -0.35)
    return c, s


def tree(w):
    # end over end, and pointing away
    d = G(-150, 0)
    f = turned(d, F)
    c, s = skirted(w, d, f, 2.0, C, B, (2.5, 2.5))
    for j in range(6):
        g = j / 5
        x = -95 + 330 * g
        y = 150 + 330 * g - 370 * g * g
        a = 0.10 + 2.75 * g
        e = G(x, 0)
        u = e
        v = W.unit(u * math.cos(a) + turned(e, F) * math.sin(a))
        p = e * (R + y + (95 if j == 0 else 40))
        w.part = "caber" if j in (0, 3) else "blur"
        if j in (0, 3):
            for q in range(6):
                w.plate(p + v * (q - 2.5) * 46, np.cross(v, S), v, (25 - 1.6 * q, 25 - 1.6 * q, 44), C)
        else:
            for q in (-1, 1):
                w.plate(p + v * q * 118, np.cross(v, S), v, (12, 11, 44), C)
                w.plate(p + v * q * 62, np.cross(v, S), v, (9, 8, 30), W.BLUE)


def corners(w):
    d = G(60, 250)                                                # round, and round, and round
    f = turned(d, F)
    c, s = skirted(w, d, f, 1.5, A, B, (1.6, 1.6))
    last = None
    for j in range(22):
        a = 0.6 * j
        r = 96 + 1.6 * j
        o = f * math.cos(a) + s * math.sin(a)
        p = c + d * (100 + 3.4 * j) + o * r
        if last is not None:
            w.part = "hammer"
            stick(w, last, p, 7, 7, A if j % 2 else W.BLUE, 0.9)
        last = p
    w.plate(last + d * 4, d, f, (34, 34, 34), A)
    d = G(80, -255)                                               # and a stone
    f = turned(d, F + S * 0.2)
    c, s = skirted(w, d, f, 1.5, B, C, (2.6, 1.5))
    for j in range(7):
        g = (j + 1) / 7
        p = c + d * (150 + 170 * g - 230 * g * g) + f * (40 + 250 * g)
        w.part = "stone"
        if j == 3:
            w.plate(p, d, f, (42, 32, 36), B)
            w.plate(p, f, d, (28, 44, 26), B)
        else:
            w.plate(p, W.unit(d + f * 0.3), f, (8, 7, 20), B)
    d = G(-210, 215)                                              # they are quite sharp
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (R + 6)
    w.part = "board"
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            w.plate(c + f * x * 46 + s * z * 46 + d * 8, d, f, (43, 11, 43), W.BLUE)
    w.part = "sword"
    for m in (-1, 1):
        v = W.unit(f + s * m)
        w.plate(c + d * 19, d, v, (8, 7, 118), C)
        w.plate(c + d * 21 - v * 46, d, np.cross(d, v), (8, 8, 30), A)
    skirted(w, W.unit(c + f * 10 + s * 28), turned(d, f), 0.85, C, A, (2.8, 1.4), 36.0)


def pipes(w):
    # forty people blowing into bags
    for i in range(5):
        for j in range(6):
            d = G(-300 + 58 * i, -345 + 45 * j + 6 * i)
            f = turned(d, F * 0.9 + S * 0.25)
            c, s = skirted(w, d, f, 0.92, A, B, (1.2, 1.2))
            w.part = "bag"
            w.plate(c + f * 20 + s * 13 + d * 60, f, W.unit(s + d * 0.3), (24, 19, 30), C)
            for m in range(3):
                stick(w, c + f * 8 + s * (19 + 6 * m) + d * 74, c - f * 12 + s * (18 + 15 * m) + d * 134, 6, 6, W.BLUE)
    d = G(12, -205)
    f = turned(d, F * 0.9 + S * 0.25)
    c, s = skirted(w, d, f, 1.15, C, C, (2.8, 1.2))
    w.part = "bag"
    stick(w, c + d * 128 + s * 30, c + d * 196 + s * 52, 8, 8, C)


def people(w):
    for i in range(64):                                           # it is only a bit of rain
        a = math.tau * (i + 0.5) / 64
        d = spot(a, 0.93 + 0.055 * (i % 3))
        f = turned(d, UP)
        c = d * (rise(d) + 4)
        person(w, c, d, f, (A, B, C)[i // 4 % 3], W.BLUE, (2.6, 2.6) if i % 6 == 0 else (2.7, 0.4) if i % 2 else (0.4, 0.4), 0.80 if i % 5 else 0.52)
        if i % 4 == 1:
            w.part = "umbrella"
            hoop(w, c + d * 122, d, f, 17, 6, 33, 6, ((A, B, C)[i // 4 % 3],), 1.8)
    for i, (x, z) in enumerate(((330, 90), (330, -60), (285, 215), (-395, 40), (-370, 175))):
        d = G(x, z)                                               # and a cake in it
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 4)
        w.part = "tent"
        for h in range(2):
            hoop(w, c + d * (30 + 0 * h), d, f, 52, 10, 54, 8, (W.BLUE, (C, A, B)[i % 3]), 0.0) if h == 0 else hoop(w, c + d * 82, d, f, 30, 10, 60, 8, (W.BLUE, (C, A, B)[i % 3]), 0.9)
        w.part = "flag"
        w.plate(c + d * 126, f, d, (7, 7, 60), B)
        w.plate(c + d * 146 + s * 21, f, s, (25, 6, 36), (C, A, B)[i % 3])


def hills(w):
    for i in range(78):
        z = 0.42 - 1.38 * (i + 0.5) / 78
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        f = turned(d, UP + S * 0.4 * math.sin(i))
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if math.acos(z) < 1.28:
            continue
        if i % 6 == 0:                                            # it has not got a roof, but it has got a ghost
            w.part = "tower"
            for h in range(3):
                for m in (-1, 1):
                    if h == 2 and m == 1:
                        continue
                    w.plate(c + s * m * 32 + d * (27 + 52 * h), s, d, (62, 10, 50), W.BLUE)
                    w.plate(c + f * m * 34 + d * (27 + 52 * h), f, d, (54, 10, 50), W.BLUE if h else B)
        elif i % 2:
            w.part = "pine"
            w.plate(c + d * 30, f, d, (12, 12, 58), B)
            for h in range(3):
                hoop(w, c + d * (58 + 32 * h), d, f, 27 - 7 * h, 6, 34, 9, (A, W.BLUE), 0.75, 0.5 * h)
        else:                                                     # they have seen it before
            w.part = "sheep"
            for m in range(3):
                e = W.unit(d + s * 0.085 * (m - 1) + f * 0.05 * (-1) ** m)
                g = turned(e, s + f * math.sin(2 * m + i))
                p = e * (rise(e) + 4)
                w.plate(p + e * 26, e, g, (31, 30, 44), W.BLUE)
                w.plate(p + e * 36 + g * 30, e, g, (14, 15, 19), B)
                for x in (-13, 13):
                    w.plate(p + e * 7 + g * x, g, np.cross(e, g), (15, 7, 22), B)
    for i in range(70):
        d = spot(2.399963 * i, 0.2 + 0.95 * ((i * 0.618) % 1.0))
        p = d * (R + 270 + 240 * ((i * 0.377) % 1.0))
        v = W.unit(-d + S * 0.25)
        w.part = "rain"
        w.plate(p, np.cross(v, F), v, (6, 6, 46), W.BLUE)


def heather(w):
    def paint(d, i, h):
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 0.95:
            return ("field", W.BLUE, False, 0)
        hi = rise(d) - R
        return ("heather", B if hi > 122 else C if hi < 62 and (i + h) % 2 else W.BLUE, (i + 2 * h) % 2 == 0 and q > 1.2, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tree(w)
    corners(w)
    pipes(w)
    people(w)
    hills(w)
    heather(w)
    core(w)
    air.fill(w, "hat", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "man", "kilt", "caber", "blur", "hammer", "stone", "sword", "bag", "flag", "umbrella", "board", "tent", "tower", "pine", "sheep", "rain", "field", "heather", "core")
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
    "whole": look(S * 720 + F * 300 + UP * 900, UP * 560, 104, UP),
    "tree": look(G(-330, 150) * (R + 190), G(70, -10) * (R + 210), 104, UP),
    "pipes": look(G(-110, -330) * (R + 120), G(-300, -240) * (R + 60), 104, UP),
    "above": look(UP * 1080 + F * 40, UP * 480, 104, F),
    "hammer": look(G(210, 90) * (R + 170), G(20, 270) * (R + 100), 104, UP),
    "far": look(-F * 900 - S * 300 + UP * 440, UP * 220, 104, UP),
}
PARTS = {"nucleus": "Splash", "membrane": "Contours", "cytoplasm": ("Lawn", "streams"), "sky": "Asagreed"}
FLORA = [
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Mass", 4), ("StagBeetle", "Space", 4), ("SwordBill", "Time", 4), ("Micromys", "Charge", 4), ("Shieldbug", "Time", 4))]
HIVES = []
