"""A long tin shed with forty people in a row, all bent over, each one taking the coat off a sheep.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onehundredandninety"
SEED = 4236
NAME = "That Is a Hundred and Ninety Before Lunch"
DESCRIPTION = "A long tin shed with forty people in a row, all bent over, each one taking the coat off a sheep. It comes off in one piece if you do it right, like a jumper. Then somebody runs with it and throws it in the air, and it opens out and lands flat on a table. The sheep goes down a slide and stands outside with nothing on, looking at the others. Everybody stops when the bell goes, and nobody can stand up straight."
ORIGIN = {
    "maker": "a farmer with nineteen thousand sheep and one long shed",
    "today": "tin, and a great deal of tea",
    "needs": "forty people with bad backs",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.30, 0.10, 0.95])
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


def L(t, q, h=0.0):
    # round the world at t, and q of the way over to one side
    return ((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)) * (R + h)


def along(t):
    return F * math.cos(t) - UP * math.sin(t)


BAYS = 34


def rise(d):
    q = abs(math.asin(max(-1.0, min(1.0, d @ S))))
    return R + 2 + 34 * min(1.0, max(0.0, (q - 0.50) / 0.35)) * (0.6 + 0.4 * math.sin(5 * d @ UP + 3 * d @ F))


def sheep(w, c, d, f, k, woolly, hue):
    s = np.cross(d, f)
    w.part = "sheep"
    if woolly:
        for x in (-15, 13):
            w.plate(c + (f * x + d * 36) * k, d, f, (38 * k, 32 * k, 27 * k), hue)
        w.plate(c + (f * 34 + d * 46) * k, W.unit(d + f * 0.4), W.unit(f - d * 0.4), (15 * k, 13 * k, 20 * k), W.BLUE)
    else:
        w.plate(c + d * 32 * k, d, f, (20 * k, 21 * k, 46 * k), W.BLUE)
        w.plate(c + (f * 33 + d * 46) * k, W.unit(d + f * 0.3), W.unit(f - d * 0.3), (13 * k, 13 * k, 20 * k), W.BLUE)
    for x in (-15, 15):
        w.plate(c + (f * x + d * 11) * k, f, s, (19 * k, 7 * k, 20 * k), B if woolly else W.BLUE)


def shearing(w):
    for i in range(BAYS):
        t = math.tau * i / BAYS
        d = W.unit(L(t, 0))
        f = along(t)
        c = L(t, -0.095, 8)                                       # bent over
        w.part = "back"
        stick(w, c - S * 12 - f * 13, c - S * 10 - f * 11 + d * 46, 12, 12, B)
        stick(w, c - S * 12 + f * 13, c - S * 10 + f * 11 + d * 46, 12, 12, B)
        w.plate(c + S * 10 + d * 58, W.unit(d - S * 0.25), W.unit(S + d * 0.25), (30, 17, 42), B)
        w.plate(c + S * 38 + d * 56, d, S, (17, 17, 17), W.BLUE)
        for m in (-1, 1):
            stick(w, c + S * 24 + f * m * 15 + d * 52, c + S * 27 + f * m * 8 + d * 28, 8, 8, B)
        w.part = "sheep"                                          # half on and half off
        w.plate(c + S * 27 + d * 18, d, f, (28, 20, 40), W.BLUE)
        w.plate(c + S * 27 + d * 21 + f * 30, d, f, (13, 14, 18), W.BLUE)
        w.part = "coat"
        for j in range(3):
            w.plate(c + S * (48 + 12 * j) + d * (9 - 2 * j) - f * (6 * j), W.unit(d + S * 0.2), f, (22, 9, 44 - 6 * j), C)
        if i % 3 == 0:                                            # it opens out
            y = (74, 118, 96, 60)[(i // 3) % 4]
            o = L(t + 0.09, 0.135, y)
            tilt = W.unit(d + f * 0.5 * math.sin(i) + S * 0.3 * math.cos(i))
            for j in range(9):
                a = math.tau * j / 8
                v, u = W.tangent_pair(tilt)
                r = 0 if j == 8 else 32
                w.plate(o + (v * math.cos(a) + u * math.sin(a)) * r - tilt * r * 0.2, W.unit(tilt + (v * math.cos(a) + u * math.sin(a)) * 0.3 * (r > 0)), v * math.cos(a) + u * math.sin(a), (22, 9, 30), C)
            p = L(t - 0.02, 0.14, 7)
            person(w, p, W.unit(p), turned(W.unit(p), f), A, W.BLUE, (2.4, 2.4), 0.72)
        if i % 3 == 1:
            w.part = "table"
            p = L(t + 0.02, 0.15, 0)
            u = W.unit(p)
            for j in range(4):
                w.plate(p + f * (j - 1.5) * 22 + u * 42, u, S, (18, 7, 62), W.BLUE)
            for m in (-1, 1):
                w.plate(p + f * m * 34 + u * 20, f, S, (36, 7, 50), A)
        # and down it goes, with nothing on
        w.part = "slide"
        a, b = L(t, -0.18, 34), L(t, -0.42, 6)
        v = W.unit(b - a)
        n = W.unit(np.cross(v, f)) if np.cross(v, f) @ d > 0 else -W.unit(np.cross(v, f))
        for j in range(3):
            w.plate(a + (b - a) * (j + 0.5) / 3, n, v, (34, 7, np.linalg.norm(b - a) / 3 * 0.95), A)
        if i % 2:
            sheep(w, a + (b - a) * 0.52 + n * 4, n, v, 0.6, False, C)


def shed(w):
    n = BAYS * 2
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        d = W.unit(L(t, 0))
        f = along(t)
        size = math.tau * (R + 170) / n
        open_ = i % 12 in (5, 6)
        for m in (-1, 1):
            w.part = "tin"
            for j in range(3):
                if open_ and j > 0:
                    continue
                z = m * (108 - 38 * j)
                h = 148 + 17 * j
                p = d * (R + h) + S * z
                w.plate(p, W.unit(d + S * m * 0.45), f, (39, 7, size * (0.96 if i % 2 else 0.8)), A if i % 2 else W.BLUE)
            if i % 2 == 0:
                w.part = "post"
                p = d * R + S * m * 114
                w.plate(p + d * 72, S, d, (10, 10, 138), B)
                stick(w, p + d * 104, d * (R + 158) + S * m * 62, 8, 8, B)
        if not open_:
            w.part = "tin"
            w.plate(d * (R + 197), d, f, (24, 8, size * 0.94), W.BLUE)
        w.part = "board"
        for j in range(5):
            w.plate(d * (R + 3) + S * (j - 2) * 42, d, f, (39, 7, size * 0.72), W.BLUE if (i + j) % 4 else B)
    for i in range(0, BAYS, 6):                                   # everybody stops
        t = math.tau * (i + 0.5) / BAYS
        d, f = W.unit(L(t, 0)), along(t)
        w.part = "bell"
        for h in range(2):
            hoop(w, d * (R + 160 - 15 * h), d, f, 9 + 6 * h, 6, 14, 7, (C,), 0.2)


def paddock(w):
    for m in (-1, 1):                                             # with, and without
        for ring, (q, n) in enumerate(((0.58, 30), (0.78, 25), (0.98, 19), (1.17, 13), (1.36, 6))):
            for i in range(n):
                t = math.tau * (i + 0.5 * (ring % 2)) / n + 0.1 * math.sin(3 * i)
                d = W.unit(L(t, m * q))
                f = turned(d, -S * m if ring < 2 or m > 0 else along(t) * (-1) ** i + S * 0.4)
                if m > 0:
                    f = turned(d, -S + along(t) * 0.35 * math.sin(2.3 * i))
                elif i % 4 == 0:
                    f = turned(d, S)
                sheep(w, d * (rise(d) + 4), d, f, 1.0 if m > 0 else 0.92, m > 0, C)
        for q in (0.48,):
            n = 44
            for i in range(n):
                if i % 11 == 4:
                    continue
                t = math.tau * i / n
                d = W.unit(L(t, m * q))
                w.part = "fence"
                w.plate(d * (rise(d) + 22), d, along(t), (8, 40, 8), B)
                for h in range(2):
                    g = W.unit(L(t + math.pi / n, m * q))
                    w.plate(g * (rise(g) + 18 + 17 * h), S, along(t + math.pi / n), (8, 6, math.tau * R * math.cos(q) / n * 0.92), B)
    for i in range(7):                                            # one eye on them
        d = W.unit(L(0.5 + 0.9 * i, 0.69))
        f = turned(d, -S)
        c = d * (rise(d) + 4)
        w.part = "dog"
        for j in range(2):
            w.plate(c + f * (j * 20 - 10) + d * 22, d, f, (13, 13, 20), B)
        w.plate(c + f * 26 + d * 27, d, f, (12, 11, 16), W.BLUE)
        w.plate(c - f * 28 + d * 20, d, f, (6, 6, 17), W.BLUE)

    def paint(d, i, h):
        q = d @ S
        if abs(q) < 0.25:
            return None
        return ("grass", (A if (i + h) % 3 == 0 else W.BLUE) if q > 0 else (B if (i + h) % 4 == 0 else W.BLUE), (i + 2 * h) % 3 == 0 and abs(q) > 0.55, 0)
    ground(w, rise, 46, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    shearing(w)
    shed(w)
    paddock(w)
    core(w)
    air.fill(w, "sheep", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "back", "coat", "sheep", "bell", "table", "slide", "post", "dog", "fence", "tin", "board", "grass", "core")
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
    "whole": look(S * 560 + UP * 820 - F * 420, UP * 520, 104, UP),
    "inside": look(L(-0.42, 0.045, 96), L(0.25, 0.03, 88), 104, UP),
    "slides": look(L(-0.35, -0.56, 150), L(0.12, -0.16, 60), 104, UP),
    "woolly": look(L(0.4, 1.0, 230), L(0.2, 0.2, 70), 104, W.unit(L(0.3, 0.3))),
    "without": look(-S * 1010 + UP * 240, -S * 300, 104, UP),
    "far": look(S * 900 + F * 420 + UP * 420, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Shears", "membrane": "Onetopofanother", "cytoplasm": ("Linen", "clumps"), "sky": "Savanna"}
FLORA = [
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("ViolinBeetle", "Space", 4), ("Butterfly", "Time", 4), ("Micromys", "Charge", 4), ("Weevil", "Charge", 4), ("Macaw", "Time", 3))]
HIVES = []
