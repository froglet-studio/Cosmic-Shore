"""A house with walls made of fifty thousand bottles, with the sun coming through it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "drankthemallhimself"
SEED = 4190
NAME = "The Walls Are Empty"
DESCRIPTION = "There was no wood. There was nothing out there but sand, and people digging for gold, and they were very thirsty people. So there was no wood, but there was no end of bottles. He put them in rows on their sides, with mud in between and the bottoms facing out, and he did not have to buy one of them. It took him a year and a half. In the evening the sun comes in through the wall, and everybody in the kitchen is green down one side and brown down the other. When the wind blows, the whole house hums. Come in at the door, wait until the sun is behind it, and go out through the hole where there is one bottle missing."
ORIGIN = {
    "maker": "sand, and nothing to build with",
    "today": "some very thirsty people",
    "needs": "one more bottle, for the hole",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.93, 0.02, 0.36])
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


LONG, WIDE, TALL = 5, 4, 5                                        # in bottles
Q = 45.0


def bottle(w, c, n, col, k=1.0, hollow=True):
    """on its side, with the bottom facing out. n is out"""
    w.part = "bottle"
    hoop(w, c, n, UP if abs(n @ UP) < 0.9 else F, 18.5 * k, 6, 42 * k, 5, (col,))
    w.part = "neck"
    hoop(w, c - n * 32 * k, n, UP if abs(n @ UP) < 0.9 else F, 7.5 * k, 3, 20 * k, 4, (col,))
    if not hollow:
        w.part = "bottle"
        w.plate(c + n * 17 * k, n, UP if abs(n @ UP) < 0.9 else F, (24 * k, 5, 24 * k), col)


def colour(i, h):
    return (A, C, W.BLUE, A, C, C, A)[(i * 3 + h * 5 + i * h) % 7]


def house(w):
    a, b = LONG * Q, WIDE * Q
    for h in range(TALL):
        y = 24 + Q * h
        for m in (-1, 1):
            for i in range(2 * LONG):
                x = (i - LONG + 0.5) * Q
                if m > 0 and i in (4, 5) and h < 3:               # the door
                    continue
                if m < 0 and i == 6 and h == 3:                   # there is one missing
                    continue
                bottle(w, P(x, m * b, y), S * m, colour(i, h), 1.0, (i + h) % 3 > 0)
            for i in range(2 * WIDE - 1):
                z = (i - WIDE + 1) * Q
                bottle(w, P(m * a, z, y), F * m, colour(i + 3, h), 1.0, (i + h) % 3 > 0)
    for m in (-1, 1):                                             # up under the roof
        for h in range(3):
            for i in range(5 - 2 * h):
                bottle(w, P(m * a, (i - 2 + h) * Q, 24 + Q * (TALL + h)), F * m, colour(i, h + 1), 1.0, True)
    for a_ in (-1, 1):                                            # posts at the corners. He did buy those
        for m in (-1, 1):
            for h in range(5):
                w.part = "post"
                w.plate(P(a_ * (a + 24), m * (b + 24), 22 + Q * h), W.unit(F * a_ + S * m), UP, (22, 20, 43), W.BLUE)
    v = 152.0
    n = 11
    for m in (-1, 1):                                             # a tin roof
        q = W.unit(UP * v - S * m * (b + 34))
        L = math.hypot(v, b + 34)
        for j in range(n):
            for i in range(4):
                if m < 0 and j in (3, 4) and i == 1:
                    continue
                w.part = "roof"
                w.plate(P((j - 5) * 48, m * (b + 34) * (1 - (i + 0.5) / 4), Q * TALL + 6 + v * (i + 0.5) / 4), W.unit(np.cross(F, q) * m + F * 0.16 * (-1) ** j), q, (46, 7, L / 4 * 0.97), B if j % 2 else W.BLUE)
    w.part = "chimney"
    for h in range(4):
        hoop(w, P(150, 56, 292 + 36 * h), UP, F, 17, 5, 35, 6, (W.BLUE,))


def kitchen(w):
    w.part = "table"
    for i in range(4):
        w.plate(P((i - 1.5) * 34, 0, 62), UP, F, (76, 9, 32), W.BLUE)
    for a_ in (-1, 1):
        for m in (-1, 1):
            w.plate(P(a_ * 56, m * 28, 30), F, UP, (9, 9, 52), W.BLUE)
    for i, (x, z) in enumerate(((-96, 0), (96, 0), (-28, 62), (30, -62))):
        c = P(x, z, 4)
        f = W.unit(-F * x - S * z)
        w.part = "man"                                            # green down one side
        s = np.cross(UP, f)
        for m in (-1, 1):
            w.plate(c + UP * 62 + s * m * 8, s, UP, (24, 14, 44), A if m > 0 else C)
            w.plate(c + UP * 97 + s * m * 5, s, UP, (18, 9, 20), A if m > 0 else C)
        w.plate(c + UP * 34, UP, f, (36, 9, 36), B)
        w.plate(c + UP * 18 + f * 18, f, UP, (24, 11, 32), W.BLUE)
    for i in range(5):
        bottle(w, P((i - 2) * 30, 12 * (-1) ** i, 86), -UP, (A, C, W.BLUE)[i % 3], 0.6)
    w.part = "stove"
    w.plate(P(150, 56, 34), F, UP, (62, 52, 60), B)
    w.plate(P(118, 56, 34), F, UP, (34, 7, 30), C)


def spare(w):
    k = 0
    for (x, z, n) in ((-330, 150, 4), (300, -260, 4), (-300, -210, 3)):    # and there are some more round the back
        for h in range(n):
            for i in range(n - h):
                for j in range(2):
                    p = P(x + 43 * j, z + (i - (n - h - 1) / 2) * 41, 0)
                    d = W.unit(p)
                    k += 1
                    bottle(w, d * (R + 21 + 36 * h), turned(d, F), colour(k, h), 1.0, True)
    for i in range(5):                                            # him
        pass
    d = W.unit(P(230, 235, 0))
    f = turned(d, F)
    person(w, d * (R + 4), d, f, C, B, (0.6, 2.2), 1.0)
    bottle(w, d * (R + 100) + f * 16 + np.cross(d, f) * 40, -d, A, 0.6)


def diggings(w):
    SEEN.clear()
    for k in range(330):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.40 or any(d @ q > math.cos(0.30) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        w.part = "heap"                                           # a heap, and the hole it came out of
        for h in range(3):
            hoop(w, c + d * (12 + 25 * h) + s * 34, d, f, 50 - 17 * h, 9 - 2 * h, 34, 10, (C, W.BLUE, C) if n % 2 else (W.BLUE, B), 0.8, 0.5 * (h % 2))
        q = c - s * 44
        for h in range(2):
            w.part = "shaft"
            hoop(w, q + d * (9 + 20 * h), d, f, 24, 6, 19, 7, (B,))
        for m in (-1, 1):
            w.plate(q + f * m * 27 + d * 66, f, d, (8, 8, 56), W.BLUE)
        w.plate(q + d * 92, d, f, (15, 15, 72), W.BLUE)
        w.plate(q + d * 68, f, d, (4, 4, 40), W.BLUE)
        if n % 3 == 0:
            person(w, c - s * 84, d, s, (A, B)[n % 2], C, (1.4, 1.4), 0.7)

    def paint(d, i, h):
        z = d @ UP
        return ("sand", (W.BLUE, C, W.BLUE, B)[(i // 2 + h) % 4], z < 0.4 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 8, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    kitchen(w)
    house(w)
    spare(w)
    diggings(w)
    core(w)
    air.fill(w, "bottle", "steps", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="lamp")
    land.first(w, "neck", "man", "table", "stove", "bottle", "post", "chimney", "roof", "shaft", "heap", "sand", "core")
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
    "whole": look(F * 720 + S * 640 + UP * 760, UP * 610, 104, UP),
    "door": look(P(-20, 420, 130), P(0, 100, 90), 104, UP),
    "wall": look(P(-150, -20, 150), P(225, -60, 130), 104, UP),
    "kitchen": look(P(168, -120, 190), P(-40, 20, 60), 104, UP),
    "hole": look(P(66, -300, 160), P(66, -100, 158), 104, UP),
    "far": look(-F * 860 - S * 560 + UP * 560, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Turbine", "membrane": "Beads", "cytoplasm": ("Uncorked", "clumps"), "sky": "Armsfolded"}
FLORA = [
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "DevilsClaw", "element": "Charge", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecocystus", "Space", 4), ("Basilisk", "Time", 4), ("Deathstalker", "Mass", 4), ("Ostrich", "Charge", 2), ("Orycteropus", "Charge", 4))]
HIVES = []
