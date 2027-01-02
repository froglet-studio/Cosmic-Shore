"""A great white horse cut into the grass of a hill, three thousand years old, that has to be scrubbed clean every seven years by the whole village.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "scrubthehorse"
SEED = 3930
NAME = "You Can Only See It From Up There"
DESCRIPTION = "It is a horse. If you stand on it, it is a path. It goes along for a bit and then it turns a corner, and there is a round place with nothing in it, and that is the eye. Somebody made it three thousand years ago, on the side of a hill, out of chalk, and they could never have seen it. It was not for them. Every seven years it gets a green face, and the whole village goes up with hammers and buckets and gives it a good scrub, and has buns. Nobody has ever missed one. There was a war, and they put turf over it so that the aeroplanes would not know where they were, and then they took the turf off again. If you stand in the eye and turn round three times you can have a wish. Some people say that it is a dog."
ORIGIN = {
    "maker": "somebody with a deer's horn, three thousand years ago",
    "today": "a horse that nobody on it can see",
    "needs": "a good scrub",
}
G0 = 456.0
H = W.frame([0.17, 0.96, 0.22], [0.95, -0.22, 0.21])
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


H = dirn(0.9, 0.30)
UP = W.unit(Y - H * (Y @ H))
RT = np.cross(UP, -H)
FORT = dirn(0.9 + 2.75, 0.10)
TOWN = dirn(0.9 - 1.85, -0.18)
STROKES = [([(-345, -70), (-300, -18), (-235, 22), (-150, 44), (-60, 38), (30, 36), (115, 62), (185, 112), (245, 134)], 20, 38),
           ([(245, 134), (292, 124), (334, 92)], 22, 13), ([(226, 84), (272, 62), (318, 56)], 17, 11),
           ([(236, 152), (222, 200)], 15, 9), ([(264, 150), (268, 200)], 15, 9),
           ([(120, 30), (118, -22), (166, -66), (240, -84)], 28, 14), ([(46, -4), (58, -62), (112, -116), (182, -134)], 26, 14),
           ([(-172, 8), (-160, -44), (-212, -98), (-196, -160)], 28, 14), ([(-88, 2), (-104, -54), (-54, -106), (-62, -168)], 26, 14)]


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)


def spot(x, y):
    return W.unit(H * 470 + RT * x + UP * y)


def curve(p, q):
    """Through every point."""
    n = len(p) - 1
    k = min(n - 1, int(q * n))
    t = q * n - k
    a, b, c, d = (np.array(p[max(0, min(n, j))], float) for j in (k - 1, k, k + 1, k + 2))
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)


def rise(d):
    return 482 + 13 * math.sin(4.2 * (d @ X) + 1) * math.sin(3.6 * (d @ Z) + 0.6) + 7 * math.sin(8 * (d @ Y) + 2 * (d @ X))


def horse(w):
    k = 0
    for p, wide, thin in STROKES:
        L = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
        n = max(2, round(L / 32))
        for i in range(n):
            a, b = curve(p, i / n), curve(p, (i + 1) / n)
            q = (i + 0.5) / n
            b0 = thin + (wide - thin) * math.sin(math.pi * min(1, 0.25 + q)) if len(p) != 9 else 18 + 22 * math.sin(math.pi * q) ** 0.7
            c, e = spot(*a), spot(*b)
            m = W.unit(c + e)
            v = W.unit(e - c)
            w.part = "chalk"
            w.plate(m * (rise(m) + 15), m, v, (b0 * 1.55, 12, np.linalg.norm(e - c) * rise(m) * 0.96), C)
            k += 1
            if k % 3 == 0:                                        # the whole village, with hammers
                s = np.cross(m, v)
                w.part = "people"
                person(w, m * (rise(m) + 17) + s * (b0 * 0.62 + 16) * (1 if k % 2 else -1), m, -s * (1 if k % 2 else -1), (B, A)[k % 2], W.BLUE, (2.2, 1.2) if k % 2 else (1.2, 1.9), 0.62)
    d = spot(276, 94)                                            # that is the eye. you can have a wish
    x, y = W.tangent_pair(d)
    for j in range(6):
        a = math.tau * j / 6
        o = x * math.cos(a) + y * math.sin(a)
        w.part = "chalk"
        w.plate(d * (rise(d) + 14) + o * 9, d, np.cross(d, o), (9, 9, 9), C)


def fort(w):
    """Two banks and a ditch. Nobody remembers who was coming."""
    x, y = W.tangent_pair(FORT)
    for R, g, hue in ((118, 26, A), (178, 18, B)):
        n = round(math.tau * R / 40)
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            if abs((a - 1.0 + math.pi) % math.tau - math.pi) < 0.24:
                continue
            o = x * math.cos(a) + y * math.sin(a)
            for z in (-1, 1):
                d = W.unit(FORT * 482 + o * (R + z * 13))
                w.part = "bank"
                w.plate(d * (rise(d) + g), W.unit(d + o * z * 1.1), np.cross(d, o), (44, 9, math.tau * R / n * 0.92), hue if z > 0 else W.BLUE)
    for i in range(7):
        a = 2.39996 * i
        o = x * math.cos(a) + y * math.sin(a)
        d = W.unit(FORT * 482 + o * 26 * math.sqrt(i))
        round_tree(w, d * (rise(d) + 6), d, 0.72, (A, B)[i % 2])


def village(w):
    x, y = W.tangent_pair(TOWN)
    for i in range(12):
        z = 1 if i % 2 else -1
        d = W.unit(TOWN * 482 + x * (-230 + 42 * i) + y * (z * 62 + 26 * math.sin(0.5 * i)))
        f = W.unit(y - d * (y @ d))
        if i == 7:
            continue
        cottage(w, d * (rise(d) + 5), d, W.unit(x - d * (x @ d)), 0.92, (C, B, C)[i % 3], (B, C, A)[i % 3])
    d = W.unit(TOWN * 482 + x * 60 + y * 150)                     # and a church
    f = W.unit(x - d * (x @ d))
    s = np.cross(d, f)
    c = d * (rise(d) + 5)
    cottage(w, c + f * 78, d, f, 1.45, W.BLUE, B)
    w.part = "house"
    for h in range(3):
        for a, b in ((f, s), (s, f)):
            for z in (-1, 1):
                w.plate(c + a * z * 26 + d * (24 + 46 * h) - f * 22, a, b, (43, 8, 42), C if h % 2 == 0 else W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        for a, b in ((f, s), (s, f)):
            w.plate(c + a * z * 13 + d * 200 - f * 22, W.unit(a * z + d * 0.28), W.unit(d - a * z * 0.28), (31, 7, 96), B)
    d = W.unit(TOWN * 482 - y * 170)                              # buns
    f = W.unit(x - d * (x @ d))
    s = np.cross(d, f)
    c = d * (rise(d) + 6)
    w.part = "table"
    w.plate(c + d * 36, d, f, (38, 7, 170), W.BLUE)
    for i in range(6):
        w.part = "bun"
        w.plate(c + d * 46 + f * (-65 + 26 * i), d, f, (15, 11, 15), C)
        w.part = "people"
        person(w, c + f * (-70 + 28 * i) + s * (44 if i % 2 else -44), d, -s if i % 2 else s, (A, B, C)[i % 3], W.BLUE, (1.7, 0.5), 0.72)


def up_there(w):
    """The only people who can see it."""
    for q, hue in ((0.95, C), (-0.9, B)):
        d = W.unit(H + UP * 0.35 * (1 if hue == C else -0.7) + RT * q)
        f = W.unit(RT - d * (RT @ d))
        s = np.cross(d, f)
        c = d * 790
        P = lambda x, y, z: c + f * x + d * y + s * z
        w.part = "plane"
        for h in (0, 1):
            for z in (-1, 1):
                w.plate(P(14 + 8 * h, -6 + 48 * h, z * 58), d, s, (42, 6, 104), hue)
        for z in (-1, 1):
            for x in (0, 26):
                w.plate(P(x, 21, z * 78), f, d, (5, 5, 46), W.BLUE)
            w.plate(P(-8, 8, z * 11), s, f, (24, 7, 104), W.BLUE)
            w.plate(P(-74, 12, z * 24), d, s, (26, 5, 38), hue)
        w.plate(P(-78, 28, 0), s, d, (28, 5, 34), hue)
        w.plate(P(52, 9, 0), f, d, (24, 14, 24), hue)
        w.plate(P(63, 9, 0), f, W.unit(d + s), (10, 4, 88), W.BLUE)
        w.part = "people"
        person(w, P(-16, 0, 0), d, f, A, C, (2.7, 0.3), 0.5)


def downs(w):
    def paint(d, i, h):
        x, y = d @ RT * 470 / max(0.2, d @ H), d @ UP * 470 / max(0.2, d @ H)
        if d @ H > 0.72:
            return ("grass", A, False, 0)
        if d @ TOWN > 0.45 or -0.2 < d @ FORT < 0.80:              # fields
            u, v = int((d @ X + 2) * 5.2), int((d @ Y + d @ Z * 0.6 + 3) * 4.4)
            return ("field", (B, W.BLUE, A, B, W.BLUE)[(3 * u + 2 * v) % 5], (i + 3 * h) % 9 == 0, 0)
        return ("grass", A if (i // 3 + h // 2) % 3 else W.BLUE, (i + 2 * h) % 9 == 0, 0)
    ground(w, rise, 30, paint)
    for i in range(46):                                           # trees, and a few sheep
        v = W.fibonacci(46)[i]
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if d @ H > 0.66 or d @ FORT > 0.88 or d @ TOWN > 0.84:
            continue
        if i % 3:
            round_tree(w, d * (rise(d) + 6), d, 0.7 + 0.35 * ((i * 0.618) % 1), (B, A)[i % 2])
        else:
            x, y = W.tangent_pair(d)
            for g in range(3):
                c = d * (rise(d) + 7) + x * (g - 1) * 44 + y * 18 * (g % 2)
                w.part = "sheep"
                w.plate(c + d * 21, d, y, (19, 17, 29), W.BLUE)
                w.plate(c + d * 27 + y * 21, y, x, (11, 13, 10), B)
                for z in (-9, 9):
                    w.plate(c + d * 6 + y * z, y, d, (12, 4, 12), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    up_there(w)
    horse(w)
    village(w)
    fort(w)
    downs(w)
    core(w)
    air.fill(w, "bucket", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="sheep")
    land.first(w, "people", "bun", "plane", "table", "chalk", "house", "roof", "trunk", "leaf", "sheep", "bank", "field", "grass", "core")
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
    "whole": look(H * 980 + UP * 120, H * 200, 92, UP),
    "eye": look(spot(300, 60) * 640 - RT * 150, spot(210, 110) * 500, 104, spot(250, 100)),
    "village": look(TOWN * 760 + W.tangent_pair(TOWN)[0] * 260, TOWN * 490, 104, TOWN),
    "fort": look(FORT * 880 + W.tangent_pair(FORT)[1] * 200, FORT * 470, 96, W.tangent_pair(FORT)[0]),
    "plane": look(W.unit(H + UP * 0.32 - RT * 0.02) * 860, W.unit(H + RT * 0.25) * 520, 104, UP),
    "far": look(eye(2.6, 960, 420), Y * 0, 106, Y),
}
PARTS = {"nucleus": "Horses", "membrane": "Oldshoe", "cytoplasm": ("Farriery", "streams"), "sky": "Trilithons"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Diplodocus", "Mass", 2), ("Tyrannosaurus", "Charge", 2), ("Stegosaur", "Time", 2), ("Rupicola", "Space", 4), ("Pachycephalosaurus", "Charge", 2))]
HIVES = []
