"""Twelve people carrying a long boat over a hill, because the lake stops here and there is another one on the far side.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "overthehilltothenextone"
SEED = 4219
NAME = "It Is Only Till the Next Lake"
DESCRIPTION = "Twelve people carrying a long boat over a hill, because the lake stops here and there is another one on the far side. All you can see of them is legs. The one in front is the only one who can see where they are going, and he is seven. Somebody has left a kettle in it. There are eleven more boats behind, and each has twenty-four legs."
ORIGIN = {
    "maker": "a lake that stops, and another one that starts",
    "today": "legs",
    "needs": "a hill, and lunch",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.22], [0.95, 0.00, 0.31])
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


def mid(t):
    # the way everybody went last year
    return 58 * math.sin(2.1 * t)


def where(d):
    return math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R


LAKES = (W.unit(F * math.sin(2.12) + UP * math.cos(2.12)), W.unit(-F * math.sin(2.05) + UP * math.cos(2.05)))


def wet(d):
    return max(math.acos(max(-1.0, min(1.0, d @ e))) * -1 + 0.70 + 0.07 * math.sin(5 * where(d)[1] / R * 2 + i) for i, e in enumerate(LAKES))


def rise(d):
    q = wet(d)
    if q > 0:
        return R - 2
    t, z = where(d)
    k = min(1.0, -q / 0.5)
    k = k * k * (3 - 2 * k)
    return R + 6 + 92 * k * (0.72 + 0.28 * math.cos(1.6 * t)) + k * 12 * math.sin(7 * d @ F + 5 * d @ S) * min(1.0, abs(z - mid(t)) / 160)


def hull(w, c, d, f, k, hue, trim, over):
    # over is 1 when it is on somebody's heads
    s = np.cross(d, f)
    g = -d if over else d
    n = 9
    for i in range(n):
        x = (i - (n - 1) / 2) / ((n - 1) / 2)
        r = (1 - abs(x) ** 2.4) * 33 + 5
        y = 16 * abs(x) ** 3
        slope = 0.34 * x * abs(x)
        w.part = "boat"
        for m in (-1, 1):
            w.plate(c + (f * x * 138 + s * m * r * 0.86 + g * (y + 4)) * k, W.unit(s * m - g * 0.35 + f * slope), W.unit(f - s * m * slope), (33 * k, 7 * k, 33 * k), hue if i % 4 else trim)
        if abs(x) < 0.9:
            w.plate(c + (f * x * 138 - g * 14) * k, g, f, (r * 1.5 * k, 7 * k, 33 * k), hue)
    w.part = "rib"
    for x in (-0.55, 0.0, 0.55):
        w.plate(c + (f * x * 138 + g * 21) * k, g, s, (9 * k, 6 * k, 60 * k), W.BLUE)


def carriers(w):
    # twenty-four legs each. Nobody has asked the legs
    for b in range(8):
        t = 1.12 - 0.315 * b
        c0 = run(t, mid(t))
        d = W.unit(c0)
        e = W.unit(run(t + 0.02, mid(t + 0.02)))
        f = turned(d, e - d)
        s = np.cross(d, f)
        c = d * rise(d)
        hue, trim = C, B
        k = 0.92
        top = max(rise(W.unit(c + f * x)) - (c + f * x) @ W.unit(c + f * x) for x in (-110, 0, 110))
        hull(w, c + d * (96 + max(0.0, top)), d, f, k, hue, trim, 1)
        for i in range(6):
            for m in (-1, 1):
                x = (i - 2.5) * 38 * k
                p = W.unit(c + f * x + s * m * 15)
                g = p * (rise(p) + 10)
                w.part = "leg"
                q = 1 if (i + (m > 0)) % 2 else -1
                hip = g + d * 42
                stick(w, g + f * 16 * q, hip + f * 2, 11, 12, W.BLUE if m > 0 else trim)
                stick(w, g - f * 15 * q + d * (0 if q > 0 else 7), hip - f * 2, 11, 12, W.BLUE if m > 0 else trim)
                w.plate(g + f * (16 * q + 5) + d * 3, d, f, (10, 7, 21), trim)
        # the one who can see
        p = W.unit(c + f * 176 * k)
        person(w, p * (rise(p) + 2), p, turned(p, f), trim, hue, (2.5, 0.4) if b == 0 else (0.4, 0.4), 0.98 if b else 0.74)
        if b in (1, 4, 6):                                        # paddles, and the lunch
            p = W.unit(c - f * 172 * k)
            person(w, p * (rise(p) + 2), p, turned(p, f), hue, trim, (0.5, 1.9), 0.84)
            w.part = "paddle"
            a = p * (rise(p) + 30) + s * 30
            stick(w, a - d * 24, a + d * 92, 8, 8, W.BLUE)
            w.plate(a + d * 106, s, d, (24, 7, 36), hue)


def afloat(w):
    for q, (l, x, z) in enumerate(((0, -0.40, 10), (0, 0.06, -120), (1, 0.42, -30), (1, 0.02, 120))):
        t = (2.12, -2.05)[l] + x
        d = W.unit(run(t, z))
        f = turned(d, F * math.cos(t) - UP * math.sin(t) + S * 0.4 * (-1) ** q)
        s = np.cross(d, f)
        c = d * (R + 16)
        hue, trim = ((B, A), (C, B), (C, B), (B, C))[q]
        hull(w, c, d, f, 1.0, hue, trim, 0)
        for i in range(5):
            e = c + f * (i - 2) * 46
            w.part = "crew"
            w.plate(e + d * 26, f, d, (28, 17, 33), trim if i % 2 else W.BLUE)
            w.plate(e + d * 52, f, d, (16, 16, 16), W.BLUE)
            w.plate(e + d * 63, d, f, (25, 6, 25), trim)
            w.part = "paddle"
            m = 1 if i % 2 else -1
            stick(w, e + d * 58 + s * m * 6, e + s * m * 52 - d * 4, 7, 7, trim)
            w.plate(e + s * m * 57 - d * 9, f, W.unit(s * m - d), (21, 6, 27), hue)
        for j in range(5):                                        # where they have been
            for m in (-1, 1):
                e = W.unit(c - f * (150 + 30 * j) + s * m * (14 + 13 * j))
                w.part = "wake"
                w.plate(e * (R + 10), W.unit(e + s * m * 0.4), W.unit(f + s * m * -0.35), (10, 6, 27), W.BLUE)


def camp(w):
    for q, (t, z) in enumerate(((0.92, 205), (-0.98, -215), (0.12, 250), (0.42, -240), (-0.45, 235))):
        d = W.unit(run(t, z))
        f = turned(d, UP - S * (z / 200))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if q < 2:                                                 # a tent, and somebody still in it
            w.part = "tent"
            for m in (-1, 1):
                for i in range(3):
                    for h in range(2):
                        w.plate(c + f * (i - 1) * 45 + s * m * (39 - 25 * h) + d * (20 + 34 * h), W.unit(s * m * 0.82 + d * 0.57), f, (39, 7, 43), (C, A)[q] if h else (B, W.BLUE)[i % 2])
            for m in (-1, 1):
                stick(w, c + f * 72 + s * m * 52, c + f * 70 + d * 80, 7, 7, W.BLUE)
            for m in (-1, 1):                                     # feet
                w.plate(c + f * 78 + s * m * 10 + d * 9, f, d, (13, 11, 23), A if q == 0 else C)
        w.part = "fire"
        g = c + f * (150 if q < 2 else 40)
        g = W.unit(g) * (rise(W.unit(g)) + 3)
        for i in range(5):
            a = math.tau * i / 5
            o = F * math.cos(a) + S * math.sin(a)
            o = turned(d, o)
            stick(w, g + o * 27, g + d * 20 + o * 3, 9, 9, B)
            w.plate(g + o * 9 + d * 34, W.unit(o + d * 0.2), W.unit(d - o * 0.3), (13, 6, 30), C)
        for i in range(3):
            a = math.tau * i / 3 + 0.4
            o = turned(d, F * math.cos(a) + S * math.sin(a))
            stick(w, g + o * 44, g + o * 3 + d * 104, 6, 6, W.BLUE)
        w.part = "kettle"                                         # it was in the boat all the time
        hoop(w, g + d * 64, d, f, 14, 6, 21, 7, (A,))
        w.plate(g + d * 78, d, f, (25, 6, 25), A)
        stick(w, g + d * 60 + f * 14, g + d * 78 + f * 32, 7, 7, A)
        person(w, g - s * 60, d, s, (A, C, B)[q % 3], (B, W.BLUE, C)[q % 3], (1.3, 0.5), 0.82)


def wood(w):
    n = 0
    for i in range(170):
        z = 1 - 2 * (i + 0.5) / 170
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        t, y = where(d)
        if wet(d) > -0.10 or abs(y - mid(t)) < 190 and abs(t) < 1.7:
            continue
        if any(d @ W.unit(run(g, h)) > 0.965 for g, h in ((0.92, 205), (-0.98, -215), (0.12, 250), (0.42, -240), (-0.45, 235), (0.80, 205), (-0.86, -200))):
            continue
        n += 1
        c = d * (rise(d) - 4)
        f = turned(d, F + S * math.sin(5 * i))
        k = 0.8 + 0.35 * ((i * 7) % 5) / 4
        if n % 5 == 0:
            w.part = "rock"
            hoop(w, c + d * 16, d, f, 31 * k, 5, 38, 11, (W.BLUE, B), 0.55, 0.1 * n)
            w.plate(c + d * 36, d, f, (40 * k, 11, 44 * k), W.BLUE)
            continue
        w.part = "trunk"
        w.plate(c + d * 25 * k, f, d, (13, 13, 48 * k), C)
        w.part = "pine"
        for h in range(4):
            hoop(w, c + d * (54 + 36 * h) * k, d, f, (35 - 8.5 * h) * k, 5, 43 * k, 7, (A, A, W.BLUE) if h % 2 else (A,), 0.62, 0.5 * (h % 2))
    for i in range(34):                                           # reeds
        a = math.tau * i / 17 + 0.1
        e = LAKES[i // 17]
        g = W.tangent_pair(e)
        d = W.unit(e * math.cos(0.60) + (g[0] * math.cos(a) + g[1] * math.sin(a)) * math.sin(0.60))
        w.part = "reed"
        for j in range(4):
            o = turned(d, F * math.cos(2.1 * j + i) + S * math.sin(2.1 * j + i))
            p = d * (R + 2) + o * 15
            stick(w, p, p + d * (62 + 12 * j) + o * 13, 7, 7, B)
            w.plate(p + d * (72 + 12 * j) + o * 15, o, d, (11, 11, 24), C)
    for i, t in enumerate((1.36, 0.60, -0.02, -0.66, -1.36)):    # to the lake. To the other lake
        d = W.unit(run(t, mid(t) + 98 * (1 if i % 2 else -1)))
        f = turned(d, F * math.cos(t) - UP * math.sin(t))
        s = np.cross(d, f)
        c = d * rise(d)
        w.part = "sign"
        w.plate(c + d * 62, s, d, (10, 10, 120), W.BLUE)
        for h, m in ((0, 1), (1, -1)):
            w.plate(c + d * (78 + 30 * h) + f * m * 24 + s * 8, s, f, (23, 7, 74), (C, B)[h])
            w.plate(c + d * (78 + 30 * h) + f * m * 68 + s * 8, s, W.unit(f + d), (15, 7, 15), (C, B)[h])


def country(w):
    def paint(d, i, h):
        t, z = where(d)
        if wet(d) > 0:
            return ("water", A if (i + 2 * h) % 5 == 0 else W.BLUE, False, 0)
        if abs(z - mid(t)) < 40 and abs(t) < 1.6:
            return ("path", C if (i + h) % 4 == 0 else W.BLUE, False, 0)
        return ("grass", (C if d @ UP < -0.15 else B) if (i // 2 + h) % 3 == 0 else W.BLUE, (i + 2 * h) % 3 == 0 and abs(z - mid(t)) > 110, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    carriers(w)
    afloat(w)
    camp(w)
    wood(w)
    country(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="tree")
    land.first(w, "man", "leg", "paddle", "kettle", "crew", "rib", "boat", "fire", "tent", "sign", "wake", "reed", "rock", "trunk", "pine", "path", "water", "grass", "core")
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
    "whole": look(F * 620 + S * 620 + UP * 720, UP * 480, 104, UP),
    "behind": look(run(-1.42, 60, 190), run(-0.4, 0, 150), 104, UP),
    "legs": look(run(0.40, 190, 160), run(-0.05, 0, 150), 104, UP),
    "front": look(run(1.62, -70, 90), run(0.95, 20, 130), 104, W.unit(run(1.5))),
    "lake": look(LAKES[1] * (R + 330) + S * 230, LAKES[1] * R, 104, UP),
    "far": look(-F * 500 - S * 860 + UP * 420, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Segments", "membrane": "Cranesover", "cytoplasm": ("Tracks", "streams"), "sky": "Noneofyourbusiness"}
FLORA = [
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Frogspawn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beaver", "Mass", 2), ("WaterBug", "Time", 4), ("Gerris", "Charge", 4), ("Clawfish", "Space", 4), ("Mudskipper", "Space", 4))]
HIVES = []
