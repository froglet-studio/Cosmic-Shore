"""Stone jars as tall as a person, hundreds of them, standing about on a grassy hill.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "somebodyverybig"
SEED = 4203
NAME = "Somebody Very Big Was Thirsty"
DESCRIPTION = "Stone jars as tall as a person, hundreds of them, standing about on a grassy hill. Nobody knows who made them or what for. The people there say that there was a giant king once, who won a battle, and wanted something to drink. Most are empty, one has a tree growing in it, one has a lid, and a boy has climbed into one to see. Nobody has ever asked why the hill goes up and down."
ORIGIN = {
    "maker": "a hill, and somebody who lay down on it",
    "today": "jars, and three thousand years of grass",
    "needs": "somebody to ask",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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


def rise(d):
    return R - 6 + 12 * math.sin(4 * d @ F) * math.cos(3 * d @ S)


def jar(w, d, k, n, lean=0.0):
    # nobody knows who made them
    f = W.unit(turned(d, F + S * math.sin(n)))
    u = W.unit(d + f * lean)
    c = d * (rise(d) - 6)
    w.part = "jar"
    col = (B, W.BLUE, B, W.BLUE)
    for i, (r, y) in enumerate(((42, 14), (55, 46), (58, 80), (50, 113), (38, 142))):
        hoop(w, c + u * y * k, u, f, r * k, 9, 33 * k, 12 * k, (B, W.BLUE, W.BLUE) if (i + n) % 2 else (W.BLUE, B, W.BLUE), (-0.45, -0.15, 0.1, 0.3, 0.45)[i], 0.5 * (i % 2))
    w.part = "rim"
    hoop(w, c + u * 164 * k, u, f, 47 * k, 10, 13 * k, 20 * k, (A,))
    if n % 5 == 1:                                                # one has a lid
        w.part = "lid"
        hoop(w, c + u * 182 * k, u, f, 32 * k, 8, 12 * k, 40 * k, (C, W.BLUE), 0.2)
        w.plate(c + u * 200 * k, u, f, (24 * k, 18 * k, 24 * k), A)
    if n % 5 == 3:                                                # and one has a tree
        w.part = "tree"
        for q in range(5):
            a = math.tau * q / 5
            o = f * math.cos(a) + np.cross(u, f) * math.sin(a)
            stick(w, c + u * 150 * k, c + (u * 235 + o * 42) * k, 9, 9, C)
            w.plate(c + (u * 252 + o * 52) * k, W.unit(u + o * 0.5), o, (46 * k, 9, 50 * k), A)
        w.plate(c + u * 285 * k, u, f, (50 * k, 9, 50 * k), A)
    if n % 7 == 2:                                                # and one has a boy
        q = c + u * 160 * k
        w.part = "man"
        w.plate(q, f, u, (24, 16, 40), C)
        hoop(w, q + u * 32, u, f, 9, 5, 22, 7, (W.BLUE,))
        for m in (-1, 1):
            stick(w, q + u * 12, q + f * 36 * k + np.cross(u, f) * m * 26 + u * 12, 8, 8, C)


SITES = ((0.62, 1.0), (0.95, 0.80), (1.25, 1.08), (1.62, 0.78), (1.95, 1.06), (2.33, 0.88), (2.72, 1.2), (3.14, 1.27), (3.55, 1.2),
         (3.95, 0.92), (4.35, 1.15), (4.7, 0.85), (5.05, 1.12), (5.4, 0.9), (5.75, 1.14), (0.15, 1.2))


def jars(w):
    for n, (a, r) in enumerate(SITES):
        jar(w, spot(a, r), 0.72 + 0.62 * ((n * 0.618) % 1.0), n, 0.26 * math.sin(2.1 * n))
    for n in range(17):
        d = spot(2.4 * n, 1.55 + 0.062 * n)
        jar(w, d, 0.75 + 0.8 * ((n * 0.618 + 0.3) % 1.0), n + 20, 0.3 * math.sin(1.7 * n))


def along(t):
    return UP * math.cos(t) + F * math.sin(t)


def sleeper(w):
    # he had one jar too many, and he has been here so long that he has grown grass
    def ring(t, h, r, n, wide, cols, flat=1.0, z=0.0, tilt=0.0, off=0.0):
        d = along(t)
        v = np.cross(S, d)
        v = v if v @ (F - d * (d @ F)) > 0 else -v
        hoop(w, d * (R + h) + S * z, v, d, r, n, wide, 14, cols, tilt, off, flat)
    w.part = "giant"
    for i in range(7):                                            # a stomach, going up and down
        t = -0.40 + 0.108 * i
        q = math.sqrt(max(0.05, 1 - ((i - 3) / 4.1) ** 2))
        ring(t, 34 + 38 * q, 62 + 82 * q, 18, 62, (A,) if i % 3 else (A, A, W.BLUE), 1.0, 0.0, 0.25 * (i - 3) / 3, 0.5 * (i % 2))
    ring(0.335, 60, 112, 14, 26, (C,), 1.1)                       # a belt
    for m in (-1, 1):
        k = 1.0 if m > 0 else 0.86
        p = [along(0.42) * (R + 62) + S * m * 58, along(0.66) * (R + 205 * k) + S * m * 78, along(0.93) * (R + 26) + S * m * 84]
        for a, b, q in ((p[0], p[1], 43), (p[1], p[2], 36)):      # knees. People call them the Twins
            v = W.unit(b - a)
            z = np.linalg.norm(b - a)
            for i in range(4):
                hoop(w, a + v * z * (i + 0.5) / 4, v, S, q, 8, z / 4 * 0.96, 13, (A,) if i % 2 else (A, W.BLUE), 0.0, 0.5 * (i % 2))
        w.plate(p[1] + UP * 30, W.unit(p[1]), F, (62, 14, 62), A)
        d = along(1.04)                                           # and boots
        for i in range(4):
            hoop(w, d * (R + 26 + 32 * i) + S * m * 86, d, F, 41 - 5 * i, 8, 31, 14, (B,), 0.1 * i, 0.5 * (i % 2))
        w.plate(d * (R + 146) + S * m * 86, d, F, (40, 14, 46), B)
        p = [along(-0.36) * (R + 70) + S * m * 128, along(-0.20) * (R + 100) + S * m * 192, along(-0.06) * (R + 226) + S * m * 112]
        for a, b, q in ((p[0], p[1], 34), (p[1], p[2], 28)):
            v = W.unit(b - a)
            z = np.linalg.norm(b - a)
            for i in range(3):
                hoop(w, a + v * z * (i + 0.5) / 3, v, UP, q, 7, z / 3 * 0.96, 12, (A,) if i % 2 else (C,), 0.0, 0.5 * (i % 2))
    # a head, on a stone
    c = along(-0.74) * (R + 86)
    d = along(-0.74 + 0.30)                                       # which way he is looking
    v = np.cross(S, d)
    v = v if v @ along(-0.3) > 0 else -v                          # towards his feet
    for i in range(5):
        b = -1.1 + 0.55 * i
        hoop(w, c + d * 84 * math.sin(b), d, v, 84 * math.cos(b), (8, 13, 15, 13, 8)[i], 44, 13, (W.BLUE,), math.sin(b) * 0.9, 0.5 * (i % 2))
    w.plate(c + d * 82, d, v, (50, 13, 50), W.BLUE)
    w.part = "face"
    for i in range(3):
        w.plate(c + d * (102 + 20 * i) + v * (12 - 4 * i), v, S, (25, 34, 54 - 13 * i), C)
    for m in (-1, 1):
        for i in range(5):                                        # shut
            b = -1 + 0.5 * i
            w.plate(c + d * (92 - 9 * abs(m * 36 + 24 * math.sin(b)) / 40) + S * (m * 36 + 24 * math.sin(b)) + v * (-20 + 13 * math.cos(b)), d, W.unit(S * math.cos(b) - v * 0.55 * math.sin(b)), (10, 22, 15), B)
        for i in range(5):                                        # a moustache that moves
            w.plate(c + d * (92 - 9 * i) + S * m * (11 + 20 * i) + v * (38 - 3 * i * (i - 3)), d, W.unit(S * m - v * (0.3 * i - 0.4)), (28 - 3 * i, 22, 21), C)
        w.plate(c + S * m * 90 + d * 8, S * m, d, (32, 15, 36), C)
    for i in range(24):                                           # and a beard, with things living in it
        x, y = i % 6 - 2.5, i // 6
        w.plate(c + v * (62 + 29 * y) + d * (74 - 8 * y - 5 * x * x) + S * x * (23 - 2.5 * y), W.unit(d + v * 0.4), v, (21, 12, 31), A if (i + y) % 3 else B)
    # his jar
    e = along(-0.055)
    g = e * (R + 214)
    u = W.unit(e + S * 0.16)
    w.part = "great"
    for i, (r, y) in enumerate(((50, 20), (68, 58), (74, 100), (66, 142), (50, 178))):
        hoop(w, g + u * y, u, F, r, 12, 41, 13, (C, C, B) if i % 2 else (C, B, C), (-0.45, -0.15, 0.1, 0.3, 0.45)[i], 0.5 * (i % 2))
    hoop(w, g + u * 206, u, F, 60, 14, 15, 24, (A,))
    for m in (-1, 1):                                             # he is holding on to it
        for i in range(4):
            w.plate(g + S * m * (86 + 2 * i) + u * (34 + 17 * i), S * m, F, (14, 16, 60), W.BLUE)


def visitors(w):
    # and that is why nobody can find him
    for i, (a, r, q) in enumerate(((0.75, 0.96, 1.6), (0.82, 1.0, 1.6), (2.05, 0.93, 3.3), (2.15, 0.96, 3.3), (4.55, 1.0, 0.5), (4.62, 1.04, 0.5), (5.6, 1.02, 2.8), (3.35, 0.78, 0.2))):
        d = spot(a, r)
        person(w, d * (rise(d) + 2), d, turned(d, UP + 0.4 * np.cross(d, UP)), (C, A, B)[i % 3], (A, C)[i % 2], ((2.6, 0.5), (0.4, 0.9), (1.2, 1.2))[i % 3], 0.62)


def grazers(w):
    w.part = "cow"
    for n, (a, r) in enumerate(((0.35, 0.8), (1.45, 1.3), (2.6, 0.72), (3.9, 1.4), (5.2, 0.7), (6.0, 1.35), (2.2, 1.6), (4.9, 1.65))):
        d = spot(a, r)
        f = turned(d, F * math.cos(n) + S * math.sin(n))
        s = np.cross(d, f)
        c = d * (rise(d) + 44)
        hoop(w, c, f, d, 19, 7, 66, 9, (W.BLUE, C, W.BLUE), 0.0)
        for x in (-24, 24):
            for m in (-1, 1):
                w.plate(c + f * x + s * m * 12 - d * 32, f, d, (9, 9, 34), W.BLUE)
        w.plate(c + f * 48 - d * 4, d, f, (20, 20, 30), C)
        for m in (-1, 1):
            w.plate(c + f * 42 + s * m * 17 + d * 12, f, W.unit(s * m + d), (6, 6, 20), A)


def country(w):
    def paint(d, i, h):
        q = 2 + 2 * math.sin(4 * d @ F + 2) * math.cos(5 * d @ S + 1)
        return ("grass", W.BLUE if d @ UP > 0.45 else (B, W.BLUE, C, W.BLUE)[int(q + 1.2 * math.sin(3 * d @ UP)) % 4], (i + 2 * h) % 5 == 0 and d @ UP < 0.5, 0)
    ground(w, rise, 40, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sleeper(w)
    jars(w)
    visitors(w)
    grazers(w)
    country(w)
    core(w)
    air.fill(w, "barrel", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cup")
    land.first(w, "face", "man", "great", "giant", "rim", "lid", "tree", "cow", "jar", "grass", "core")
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
    "whole": look(S * 480 + UP * 960 - F * 60, UP * 470, 104, F),
    "face": look(along(-0.60) * 890 + S * 50, along(-0.66) * 520, 104, F),
    "jars": look(spot(0.75, 0.9) * 760, spot(1.6, 0.98) * 580, 104, UP),
    "knees": look(along(0.80) * 950, UP * 560 - F * 40, 104, UP),
    "low": look(spot(4.1, 1.35) * 640, spot(4.5, 0.6) * 620, 104, UP),
    "far": look(-F * 900 - S * 420 + UP * 520, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Viewfromuphere", "cytoplasm": ("Tomb", "even"), "sky": "Moai"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Charge", 4), ("Kudu", "Time", 2), ("Weta", "Space", 4), ("Pachycephalosaurus", "Mass", 2), ("Tiger", "Charge", 2))]
HIVES = []
