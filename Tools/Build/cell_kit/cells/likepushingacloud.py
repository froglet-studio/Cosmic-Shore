"""Three hundred people in a park at six in the morning, all pushing the same thing very slowly, and there is nothing there.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "likepushingacloud"
SEED = 4220
NAME = "As if You Were Pushing a Cloud"
DESCRIPTION = "Three hundred people in a park at six in the morning, all pushing the same thing very slowly, and there is nothing there. They all have one knee bent. They will have finished moving that arm by about twenty past. The teacher is up on the steps, and she is ninety-one. A dog came through the middle and even the dog went slowly. The man in the third row is late, and he is not allowed to hurry."
ORIGIN = {
    "maker": "a park that opens at half past five",
    "today": "the sun, just",
    "needs": "everybody to breathe out",
}
G0 = 456.0
H = W.frame([0.18, 0.96, 0.20], [0.95, 0.02, 0.31])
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


def rise(d):
    if d @ UP > 0.45:
        return R - 2
    return R - 2 + 30 * min(1.0, (0.45 - d @ UP) / 0.3) * (1 + 0.6 * math.sin(6 * d @ F) * math.cos(5 * d @ S))


def slowly(w, d, look, k, hue, legs, late=0.0, shade=True):
    # one knee bent. Breathe out
    c = d * (rise(d) + 3)
    f = turned(d, look)
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "leg"
    stick(w, at(-39, 13, 3), at(-3, 7, 45), 13 * k, 15 * k, legs)
    stick(w, at(-1, -8, 44), at(24, -11, 35), 14 * k, 15 * k, legs)
    stick(w, at(25, -11, 33), at(21, -11, 3), 12 * k, 13 * k, legs)
    w.part = "coat"
    w.plate(at(5, 0, 63), W.unit(f - d * 0.12), W.unit(d + f * 0.12), (32 * k, 19 * k, 40 * k), hue)
    w.part = "head"
    w.plate(at(12, 0, 95), f, d, (17 * k, 17 * k, 18 * k), W.BLUE)
    w.part = "arm"
    for m in (-1, 1):
        a = 0.05 - late
        e = at(10, m * 16, 76)
        g = e + (f * math.cos(a) + d * math.sin(a)) * 42 * k - s * m * 3 * k
        stick(w, e, g, 10 * k, 11 * k, hue)
        w.plate(g + f * 5 * k + d * 6 * k, f, d, (12 * k, 6 * k, 19 * k), W.BLUE)
    if shade:                                                     # as long as that, at this time of day
        w.part = "shadow"
        for i in range(2):
            p = W.unit(c - f * (66 + 54 * i) * k)
            w.plate(p * (rise(p) + 10), p, turned(p, f), ((28, 17)[i] * k, 6, 51 * k), B)


def G(x, z):
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def everybody(w):
    for i in range(12):
        x = 205 - 53 * i
        for j in range(19):
            z = (j - 9) * 57 + 28 * (i % 2)
            if math.hypot(x, z) > 455 or abs(z) > 430:
                continue
            if i == 2 and j == 7:                                 # he is not allowed to hurry
                slowly(w, G(x, z), F, 0.80, C, W.BLUE, 1.25)
            elif i == 6 and j in (9, 10):
                continue
            else:
                slowly(w, G(x, z), F, 0.80, A, W.BLUE)
    d = G(-112, 28)                                               # even the dog
    c = d * (R + 2)
    f = turned(d, S)
    s = np.cross(d, f)
    w.part = "dog"
    for i in range(3):
        w.plate(c + f * (i - 1) * 22 + d * 34, d, f, (20, 19, 21), C)
    for x in (-24, 22):
        for m in (-1, 1):
            stick(w, c + f * (x + 7 * m) + s * m * 8, c + f * x + s * m * 7 + d * 27, 7, 7, C)
    w.plate(c + f * 42 + d * 50, d, f, (17, 17, 21), C)
    w.plate(c + f * 57 + d * 46, d, f, (10, 10, 13), W.BLUE)
    for m in (-1, 1):
        w.plate(c + f * 37 + d * 61 + s * m * 8, s, d, (9, 5, 14), B)
    stick(w, c - f * 33 + d * 40, c - f * 48 + d * 64, 6, 6, C)


def teacher(w):
    # she is ninety-one
    d = G(330, 0)
    f = turned(d, -F)
    s = np.cross(d, f)
    c = d * (R - 2)
    w.part = "step"
    for h in range(4):
        for i in range(7 - h // 2):
            n = 7 - h // 2
            w.plate(c + d * (11 + 21 * h) - f * (15 * h - 30) + s * (i - (n - 1) / 2) * 55, d, s, (62, 17, 53), W.BLUE if (i + h) % 2 else C)
    e = c + d * 82 - f * 24
    old, w.part = 1.45, "teacher"

    def at(x, z, y):
        return e + (f * x + s * z + d * y) * old
    stick(w, at(-39, 13, 3), at(-3, 7, 45), 15 * old, 16 * old, W.BLUE)
    stick(w, at(-1, -8, 44), at(24, -11, 35), 15 * old, 16 * old, W.BLUE)
    stick(w, at(25, -11, 33), at(21, -11, 3), 13 * old, 14 * old, W.BLUE)
    w.plate(at(5, 0, 63), W.unit(f - d * 0.12), W.unit(d + f * 0.12), (33 * old, 20 * old, 40 * old), B)
    w.plate(at(12, 0, 95), f, d, (17 * old, 17 * old, 18 * old), W.BLUE)
    w.plate(at(4, 0, 103), W.unit(d - f * 0.5), s, (17 * old, 8 * old, 21 * old), A)
    for m in (-1, 1):
        stick(w, at(10, m * 17, 76), at(50, m * 14, 79), 10 * old, 11 * old, B)
        w.plate(at(56, m * 14, 86), f, d, (12 * old, 6 * old, 19 * old), W.BLUE)
    # a roof with the corners turned up, behind her
    g = c + d * 78 - f * 128
    w.part = "post"
    for z in (-140, -48, 48, 140):
        for h in range(3):
            w.plate(g + s * z + d * (28 + 54 * h) + f * 34, f, d, (17, 17, 51), C)
    for h in range(2):
        for x in range(8 - 2 * h):
            n = 8 - 2 * h
            z = (x - (n - 1) / 2)
            y = 178 + 72 * h + 2.4 * z * z
            for m in (-1, 1):
                w.part = "roof"
                w.plate(g + s * z * 51 + d * y + f * m * (32 - 6 * h), W.unit(d + f * m * 0.62 - s * 0.095 * z), W.unit(s + d * 0.095 * z), (62 - 8 * h, 9, 50), C if m > 0 or h else B)
    w.plate(g + d * 290, f, d, (24, 24, 48), A)


def sun(w):
    # not all of it yet
    c = F * 760 + UP * 380
    v = W.unit(UP * 250 - c)
    w.part = "sun"
    for r, n, col in ((34, 5, C), (78, 10, C), (122, 16, C), (166, 21, C)):
        hoop(w, c, v, UP, r, n, 9, 40, (col,))
    for i in range(18):
        a = math.tau * i / 18
        o = W.unit(np.cross(v, UP)) * math.cos(a) + W.unit(np.cross(v, np.cross(v, UP))) * math.sin(a)
        for j in range(2):
            w.plate(c + o * (222 + 50 * j), v, o, (17 - 5 * j, 8, 44), (C, A)[j] if i % 2 else C)


def trees(w):
    for i in range(30):
        side = 1 if i % 2 else -1
        q = i // 2
        if q < 9:
            d = spot(side * (0.95 + 0.20 * q), 1.17 + 0.09 * (q % 3))
        else:
            a = math.tau * i / 12
            d = W.unit(-UP * (0.45 + 0.35 * (i % 3)) + F * math.cos(a) + S * math.sin(a))
        f = turned(d, F + UP * 0.1)
        c = d * (rise(d) - 5)
        k = 0.95 + 0.12 * (i % 3)
        lean = turned(d, UP) * 0.22
        w.part = "trunk"
        for h in range(4):
            w.plate(c + (d * (22 + 40 * h) + lean * 1.4 * h * h * 6) * k, f, W.unit(d + lean * 0.35 * h), (19 - 3 * h, 19 - 3 * h, 41 * k), B)
        top = c + (d * 190 + lean * 76) * k
        w.part = "leaf"
        for j in range(5):
            r = (34, 60, 66, 48, 20)[j]
            hoop(w, top + d * (j - 2) * 29 * k, d, f, r * k, (5, 8, 9, 7, 4)[j], 33 * k, 9, ((C, C, W.BLUE), (C, C, C), (C, A, C))[(i + j) % 3], 0.42 * (j - 2), 0.5 * (j % 2))
        if i % 6 == 1:                                            # they bring the birds as well
            p = c + lean * 90 + turned(d, UP) * 62 + d * 116
            w.part = "cage"
            stick(w, p + d * 30, p + d * 74, 6, 6, W.BLUE)
            hoop(w, p, d, f, 19, 6, 40, 5, (C, W.BLUE))
            w.plate(p, d, f, (10, 11, 20), A)


def town(w):
    # it has not got up
    n = 0
    for i in range(46):
        z = -0.12 - 0.80 * (i + 0.5) / 46
        a = 2.399963 * i
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        n += 1
        f = turned(d, F + UP * 0.1)
        s = np.cross(d, f)
        c = d * (rise(d) - 4)
        many, col = 2 + (i * 7) % 5, (C, B, W.BLUE, B, C)[i % 5]
        for h in range(many):
            w.part = "house"
            for m in (-1, 1):
                w.plate(c + f * m * 32 + d * (26 + 48 * h), f, d, (68, 8, 46), col)
                w.plate(c + s * m * 36 + d * (26 + 48 * h), s, d, (54, 8, 46), col)
            w.part = "window"                                     # one of them has
            if (i * 5 + h * 3) % 4 == 0:
                w.plate(c + f * 39 + d * (28 + 48 * h), f, d, (26, 7, 24), A)
        w.part = "house"
        w.plate(c + d * (54 + 48 * (many - 1)), d, f, (78, 9, 74), W.BLUE if col != W.BLUE else B)


def park(w):
    def paint(d, i, h):
        if d @ UP > 0.50:
            return ("square", W.BLUE, False, 0)
        return ("grass", (W.BLUE, W.BLUE, B)[(i // 2 + h) % 3], (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    everybody(w)
    teacher(w)
    sun(w)
    trees(w)
    town(w)
    park(w)
    core(w)
    air.fill(w, "tree", "flags", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="cloud")
    land.first(w, "arm", "head", "coat", "leg", "teacher", "dog", "cage", "window", "shadow", "post", "roof", "step", "sun", "trunk", "leaf", "house", "square", "grass", "core")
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
    "whole": look(-F * 760 + S * 420 + UP * 860, UP * 480, 104, UP),
    "rows": look(G(-420, 60) * (R + 190), G(260, 0) * (R + 120), 104, UP),
    "teacher": look(G(150, 90) * (R + 135), G(330, 0) * (R + 150), 104, UP),
    "faces": look(G(330, -60) * (R + 330), G(-60, 0) * (R + 10), 104, UP),
    "shadows": look(UP * 940 - F * 200, UP * 470, 104, F),
    "far": look(F * 480 - S * 960 + UP * 380, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Fountains", "membrane": "Lethimoutabit", "cytoplasm": ("Orchard", "layers"), "sky": "Slowcoaches"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamydoselachus", "Charge", 4), ("Latimeria", "Space", 4), ("Phyllosoma", "Mass", 4), ("Hylobates", "Time", 4), ("Apteryx", "Time", 4))]
HIVES = []
