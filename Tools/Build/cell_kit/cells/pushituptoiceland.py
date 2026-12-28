"""A room under a street with a map of the whole sea on the table, and people pushing the ships about with sticks.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pushituptoiceland"
SEED = 4256
NAME = "Push It Up a Bit Toward Iceland"
DESCRIPTION = "A room under a street with a map of the whole sea on the table, and people pushing the ships about with sticks. Somebody has a telephone on each ear and says a number, and somebody leans over with a long rake and moves forty ships an inch. That was last Tuesday, but it is the best that they have got. The ones up on the balcony look down and do not say anything. There is a clock with coloured pieces, so that you know how old an arrow is."
ORIGIN = {
    "maker": "a cellar under a street",
    "today": "a map, and a very long stick",
    "needs": "somebody to ring up with a number",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.28], [0.88, 0.20, 0.42])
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


V, _ = land.ball()


def shore(d):
    x, y, z = d @ F, d @ S, d @ UP
    return (math.sin(2.3 * x + 1.7 * y + 0.6) + math.sin(2.9 * y - 1.9 * z + 2.1) + math.sin(3.1 * z + 2.2 * x - 0.4)
            + 0.45 * math.sin(6.1 * x - 5.2 * y + 1.0) + 0.35 * math.sin(7.3 * z + 5.7 * y))


def dry(d):
    return shore(d) > 0.85


def rise(d):
    return R + (15 if dry(d) else 1)


def ship(w, d, f, k, hue):
    s = np.cross(d, f)
    c = d * (R + 5)
    w.part = "ship"
    w.plate(c + d * 11 * k, d, f, (24 * k, 14 * k, 52 * k), hue)
    w.plate(c + (d * 13 + f * 34) * k, W.unit(d + f * 0.4), f, (15 * k, 12 * k, 22 * k), hue)
    w.plate(c + (d * 26 - f * 6) * k, d, f, (14 * k, 14 * k, 20 * k), W.BLUE)
    w.plate(c + (d * 42 - f * 6) * k, f, d, (7 * k, 7 * k, 17 * k), hue)


def sea(i, n, shift=0.0):
    z = 1 - 2 * (i + 0.5) / n
    a = 2.399963 * i + shift
    return UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(max(0.0, 1 - z * z))


def convoys(w):
    # forty ships, an inch
    made = []
    for i in range(160):
        d = sea(i, 160, 0.7)
        if shore(d) > 0.15 or len(made) > 21 or any(d @ e > 0.87 for e in made):
            continue
        made.append(d)
        n = len(made)
        hue = B if n % 3 == 0 else C
        f = turned(d, np.cross(d, UP * math.cos(n) + F * math.sin(n)) + 0.01 * S)
        s = np.cross(d, f)
        for a in range(3):
            for b in range(3):
                e = W.unit(d * R + f * (62 * a - 62) + s * (44 * b - 44))
                if not dry(e):
                    ship(w, e, turned(e, f), 0.72, hue)
        w.part = "arrow"                                          # so that you know how old it is
        for j in range(5):
            e = W.unit(d * R - f * (120 + 42 * j) + s * 0.05 * (j * j) * 42)
            w.plate(e * (rise(e) + 9), e, turned(e, f), (15, 7, 31), (C, C, B, B, A)[j] if hue is C else (B, B, A, A, C)[j])
        e = W.unit(d * R + s * 92)                                # with a number on it
        w.part = "block"
        for h in range(3):
            w.plate(e * (rise(e) + 14 + 22 * h), f, s, (19, 13, 42 - 6 * h), (B, W.BLUE, C)[h])
        if n % 2 == 1:
            p = W.unit(d * R + f * 210)
            g = turned(p, -f)
            person(w, p * (rise(p) + 4), p, g, A, C if n % 4 == 1 else B, (1.25, 1.25), 1.55)
            t = np.cross(p, g)
            w.part = "rake"
            q = W.unit(d * R + f * 108)
            stick(w, p * (rise(p) + 92) + g * 44, q * (R + 40) + f * 10, 8, 8, W.BLUE)
            w.plate(q * (R + 29), q, np.cross(q, f), (12, 17, 128), C)


def balcony(w):
    # and do not say anything
    n = 56
    for i in range(n):
        a = math.tau * i / n
        o = F * math.cos(a) + S * math.sin(a)
        v = np.cross(UP, o)
        c = o * 905 + UP * 250
        wide = math.tau * 905 / n
        w.part = "balcony"
        w.plate(c, UP, v, (86, 11, wide * 0.95), B)
        w.plate(c - o * 42 + UP * 62, UP, v, (9, 9, wide * 0.95), B)
        w.plate(c - o * 42 + UP * 32, o, UP, (8, 8, 48), B)
        if i % 7 == 0:
            w.part = "bracket"
            stick(w, c - UP * 12 + o * 34, c - UP * 150 + o * 70, 14, 14, A)
        if i % 3 == 0:
            g = W.unit(-o - UP * 0.2)
            person(w, c + UP * 7 + o * 6, UP, -o, (W.BLUE, A, B)[(i // 3) % 3], (B, C, A)[(i // 3) % 3], (0.9, 0.9) if i % 2 else (0.5, 1.4), 1.1)
    for j in range(5):                                            # lamps with green shades
        a = math.tau * j / 5 + 0.4
        o = F * math.cos(a) + S * math.sin(a)
        c = UP * 860 + o * 250
        w.part = "lamp"
        w.plate(c + UP * 105, o, UP, (6, 6, 150), W.BLUE)
        for h in range(2):
            hoop(w, c + UP * (14 - 24 * h), UP, o, 24 + 24 * h, 9 + 3 * h, 28, 7, (A,), 0.75)
        w.plate(c - UP * 20, UP, o, (30, 22, 30), C)


def clock(w):
    o = -F
    c = o * 960 + UP * 520
    v = np.cross(UP, o)
    w.part = "clock"
    for i in range(24):
        a = math.tau * (i + 0.5) / 24
        u = UP * math.cos(a) - v * math.sin(a)
        w.plate(c + u * 96, o, np.cross(o, u), (54, 9, 23), (C, B, A)[(i // 2) % 3])
        if i % 2 == 0:
            w.plate(c + u * 134, o, np.cross(o, u), (13, 11, 64), W.BLUE)
    for a, r, h in ((2.1, 62, 11), (5.5, 96, 8)):
        u = UP * math.cos(a) - v * math.sin(a)
        stick(w, c - o * 16, c - o * 16 + u * r, h, h, W.BLUE)


def telephones(w):
    for i in range(9):
        d = sea(i * 7 + 3, 66, 0.2)
        if not dry(d):
            continue
        f = turned(d, UP + F * 0.3)
        s = np.cross(d, f)
        person(w, d * (rise(d) + 4), d, f, B, A, (2.3, 2.3), 1.25)
        w.part = "telephone"
        c = d * (rise(d) + 4) + f * 66
        w.plate(c + d * 42, d, s, (46, 8, 96), A)
        for m in (-1, 1):
            w.plate(c + d * 19 + s * m * 38, f, d, (9, 9, 36), A)
            w.plate(c + d * 56 + s * m * 24, W.unit(d + f * 0.4), s, (22, 15, 25), C)


def map(w):
    def paint(d, i, h):
        v = shore(d)
        if v > 0.85:
            return ("country", C if v < 1.8 else B, (i + 2 * h) % 2 == 0 and v > 1.0, 0)
        if v > 0.55:
            return ("coast", W.BLUE, False, 0)
        return ("water", A if h % 6 == 0 else W.BLUE, (i + 2 * h) % 3 == 0 and v < 0.2, 0)
    ground(w, rise, 60, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    convoys(w)
    telephones(w)
    clock(w)
    balcony(w)
    map(w)
    core(w)
    air.fill(w, "boat", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="clock")
    land.first(w, "arrow", "ship", "block", "rake", "man", "telephone", "lamp", "clock", "bracket", "balcony", "coast", "country", "water", "core")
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
    "whole": look(S * 780 + F * 420 + UP * 780, UP * 180, 104, UP),
    "up": look(F * 620 + UP * 190, -F * 900 + UP * 560, 104, UP),
    "ships": look(UP * 760 + F * 330, UP * 440 - F * 120, 104, UP),
    "balcony": look(F * 800 + S * 330 + UP * 390, S * 860 + F * 60 + UP * 270, 104, UP),
    "down": look(UP * 1120 + F * 30, UP * 300, 104, F),
    "far": look(-F * 600 + S * 700 - UP * 420, UP * 100, 104, UP),
}
PARTS = {"nucleus": "Chessmen", "membrane": "Treasuremap", "cytoplasm": ("Endgame", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wobbegong", "Time", 4), ("Thunnus", "Charge", 4), ("Hapalochlaena", "Space", 4), ("Cowfish", "Mass", 4), ("Megaptera", "Charge", 2))]
HIVES = []
