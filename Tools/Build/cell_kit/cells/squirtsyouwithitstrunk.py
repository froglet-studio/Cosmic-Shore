"""A wooden elephant as high as a house, walking through a town with fifty people on its back.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "squirtsyouwithitstrunk"
SEED = 4212
NAME = "It Does Not Like Umbrellas"
DESCRIPTION = "A wooden elephant as high as a house, walking through a town with fifty people on its back. There is a staircase inside it, and a balcony on each side, and sixteen people in blue overalls who oil it. The ears are leather. It goes at about the speed of somebody with nowhere to be, and it looks at you, and then it squirts you with its trunk."
ORIGIN = {
    "maker": "a shipyard with no more ships to build",
    "today": "forty tons of wood, and sixteen people in blue overalls",
    "needs": "no umbrellas",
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


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def rise(d):
    return R - 6


def elephant(w):
    # it goes at about the speed of somebody with nowhere to be
    c = UP * (R + 2)

    def at(x, z, y):
        return c + F * x + S * z + UP * y
    w.part = "body"
    for i, (x, r, y) in enumerate(((-150, 44, 250), (-118, 82, 248), (-80, 100, 246), (-40, 106, 244), (0, 106, 246), (40, 102, 250), (78, 90, 256), (110, 66, 264))):
        hoop(w, at(x, 0, y), F, UP, r, 15, 37, 12, (C, C, W.BLUE) if i % 2 else (C, C, C, B, C), 0.35 if x > 90 else -0.35 if x < -110 else 0.0, 0.5 * (i % 2))
    w.plate(at(-172, 0, 250), F, UP, (56, 12, 56), B)
    w.part = "leg"
    for x, m, k in ((82, 1, 26), (82, -1, -20), (-92, 1, -24), (-92, -1, 24)):       # one, two, three, four
        hip, knee, foot = at(x, m * 58, 196), at(x + k * 0.9, m * 62, 104), at(x + k * 1.5 - 6, m * 62, 24 if k > 0 else 14)
        for p, q, r in ((hip, knee, 33), (knee, foot, 27)):
            v = W.unit(q - p)
            z = np.linalg.norm(q - p)
            for i in range(3):
                hoop(w, p + v * z * (i + 0.5) / 3, v, S, r - 2 * i, 7, z / 3 * 0.95, 10, (C, W.BLUE) if i % 2 else (C,), 0.0, 0.5 * (i % 2))
        hoop(w, knee, S, UP, 17, 7, 74, 8, (A,))                  # you can see how it works, they don't mind
        hoop(w, foot - UP * 6, UP, F, 31, 8, 19, 12, (B,))
        for i in range(3):
            w.plate(foot + F * 34 + S * (i - 1) * 19 - UP * 8, F, S, (13, 8, 15), W.BLUE)
    w.part = "head"
    h = at(178, 0, 300)
    for i in range(5):
        b = -1.0 + 0.5 * i
        hoop(w, h + F * 72 * math.sin(b), F, UP, 74 * math.cos(b) + 4, (8, 12, 13, 12, 8)[i], 37, 12, (C, C, W.BLUE) if i == 2 else (C,), math.sin(b) * 0.8, 0.5 * (i % 2))
    for m in (-1, 1):
        w.part = "ear"                                            # the ears are leather
        for i in range(5):
            for j in range(3):
                a = -1.25 + 0.62 * i
                r = 52 + 46 * j
                if j == 2 and i == 0:
                    continue
                w.plate(h - F * (18 + 16 * j) + S * m * (62 + r * math.cos(a) * 0.80) + UP * (12 + r * math.sin(a) * 0.98), W.unit(F + S * m * (0.45 + 0.12 * math.sin(i))), W.unit(-S * m * math.sin(a) + UP * math.cos(a)), (43, 8, 0.58 * r), B if (i + j) % 4 else W.BLUE)
        w.part = "eye"
        w.plate(h + F * 47 + S * m * 49 + UP * 16, W.unit(F + S * m * 1.2), UP, (22, 10, 20), A)
        w.plate(h + F * 53 + S * m * 55 + UP * 17, W.unit(F + S * m * 1.2), UP, (9, 9, 11), B)
        w.plate(h + F * 50 + S * m * 51 + UP * 32, W.unit(F + S * m * 1.2 + UP * 0.7), W.unit(S - F * m * 1.2), (12, 8, 31), W.BLUE)
        w.part = "tusk"
        p = h + F * 58 + S * m * 33 - UP * 42
        for i in range(4):
            q = p + F * 31 + UP * (-15 + 14 * i) + S * m * 5
            stick(w, p, q, 17 - 3 * i, 17 - 3 * i, W.BLUE)
            p = q
    p = h + F * 72 - UP * 22                                      # it looks at you, and then
    w.part = "trunk"
    for i, (x, y) in enumerate(((26, -38), (20, -48), (24, -46), (38, -28), (43, 4), (30, 32), (17, 38), (24, 26))):
        q = p + F * x + UP * y + S * 5 * math.sin(i)
        v = W.unit(q - p)
        hoop(w, (p + q) / 2, v, S, 27 - 2.0 * i, 7, np.linalg.norm(q - p) * 0.95, 9, (C, W.BLUE) if i % 2 else (B, C), 0.0, 0.5 * (i % 2))
        p = q
    w.part = "water"
    for j in range(5):
        for i in range(9):
            t = (i + 0.6) / 9
            e = p + F * (190 * t * (0.75 + 0.11 * j)) + S * (j - 2) * 62 * t + UP * (52 * t - 215 * t * t * (0.75 + 0.1 * (j % 2)))
            v = W.unit(F * 190 + S * (j - 2) * 62 + UP * (52 - 400 * t))
            if np.linalg.norm(e) > R + 16:
                w.plate(e, W.unit(np.cross(v, S)), v, (12 + 9 * t, 7, 24), A if (i + j) % 3 else W.BLUE)
    # fifty people, a balcony each side, and a roof
    for m in (-1, 1):
        w.part = "balcony"
        for i in range(6):
            w.plate(at(-92 + 34 * i, m * 122, 258), UP, F, (30, 9, 33), B)
            w.plate(at(-92 + 34 * i, m * 136, 284), S * m, F, (8, 7, 33), A)
            w.plate(at(-109 + 34 * i, m * 136, 272), S * m, UP, (7, 7, 26), A)
        for i in range(5):
            person(w, at(-76 + 35 * i, m * 122, 263), UP, S * m, (A, C, B)[i % 3], (B, A, W.BLUE)[i % 3], ((1.4, 0.4), (0.4, 0.4), (2.6, 0.8))[i % 3], 0.56)
    w.part = "house"
    for i in range(4):
        for m in (-1, 1):
            w.plate(at(-90 + 45 * i, m * 26, 358), UP, F, (50, 9, 43), B)
            w.plate(at(-90 + 45 * i, m * 48, 372), S * m, F, (17, 7, 43), A)
            stick(w, at(-108 + 48 * i, m * 46, 364), at(-108 + 48 * i, m * 46, 438), 8, 8, W.BLUE)
            w.plate(at(-90 + 45 * i, m * 30, 452), W.unit(UP + S * m * 0.55), F, (66, 9, 43), A if i % 2 else B)
        w.plate(at(-90 + 45 * i, 0, 474), UP, F, (17, 12, 43), C)
        for m in (-1, 1):
            person(w, at(-88 + 45 * i, m * 27, 363), UP, S * m, (C, W.BLUE, A)[(i + m) % 3], (A, B, C)[i % 3], ((0.5, 2.4), (1.2, 1.2))[i % 2], 0.52)
    person(w, h + F * 6 + UP * 74, UP, F, W.BLUE, A, (1.4, 1.4), 0.66)


def town(w):
    # shut the windows
    for m in (-1, 1):
        for i in range(26):
            t = math.tau * (i + 0.5 * (m > 0)) / 26
            z = m * (292 + 14 * math.sin(3 * i))
            c = run(t, z, -6)
            d = W.unit(c)
            f = turned(d, -S * m)
            s = np.cross(d, f)
            many, col = 2 + (i * 5 + m) % 3, (B, C, W.BLUE, B, A)[(i + (m > 0) * 2) % 5]
            for h in range(many):
                w.part = "wall"
                w.plate(c + d * (29 + 56 * h), f, d, (92, 11, 53), col)
                for q in (-1, 1):
                    if h % 2 == 0:
                        w.plate(c + d * (56 + 56 * h) + s * q * 46 - f * 36, s, d, (60, 10, 108), col)
                    w.part = "window"
                    w.plate(c + d * (31 + 56 * h) + s * q * 22 + f * 9, f, d, (21, 7, 33), A if col != A else W.BLUE)
            w.part = "roof"
            y = 56 * many + 4
            for q in (-1, 1):
                w.plate(c + d * (y + 17) + f * (4 if q > 0 else -56) - f * 0, W.unit(d + f * q * 0.8), s, (52, 9, 98), C if col != C else B)


def crowd(w):
    for i in range(40):
        t = -1.0 + 0.105 * (i // 2)
        m = 1 if i % 2 else -1
        c = run(t, m * (196 + 22 * math.sin(2.3 * i)), -2)
        d = W.unit(c)
        f = turned(d, -S * m + F * (0.0 - math.sin(t)))
        k = 0.66 if i % 5 else 0.42
        person(w, c, d, f, (A, C, B)[i % 3], (B, W.BLUE, C)[i % 3], ((2.5, 0.6), (0.4, 0.4), (2.6, 2.6))[i % 3], k)
        if i % 4 == 1:                                            # it does not like those
            w.part = "umbrella"
            hoop(w, c + d * 100 * k / 0.66, d, f, 25, 7, 33, 6, (A, C) if i % 8 == 1 else (B, A), 1.5)
            stick(w, c + d * 60 * k / 0.66 + f * 9, c + d * 104 * k / 0.66 + f * 3, 5, 5, W.BLUE)
    for i in range(8):                                            # and the ones who oil it
        t, m = -0.34 + 0.10 * (i // 2 * 2), 1 if i % 2 else -1
        c = run(t, m * 118, -2)
        d = W.unit(c)
        person(w, c, d, F - d * (F @ d), A, W.BLUE, (0.6, 2.2) if i % 3 else (1.5, 1.5), 0.68)


def country(w):
    def paint(d, i, h):
        z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * R
        if z < 245:
            return ("street", W.BLUE if (i + h) % 5 else C, False, 0)
        return ("garden", (A, W.BLUE, B)[(i // 2 + h) % 3], (i + 2 * h) % 3 == 0 and z > 390, 0)
    ground(w, rise, 45, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    elephant(w)
    crowd(w)
    town(w)
    country(w)
    core(w)
    air.fill(w, "palm", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "man", "eye", "tusk", "trunk", "leg", "head", "ear", "house", "balcony", "water", "umbrella", "body", "window", "roof", "wall", "street", "garden", "core")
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
    "whole": look(F * 760 + S * 330 + UP * 860, UP * 680, 104, UP),
    "wet": look(UP * 610 + F * 500 + S * 40, UP * 740 + F * 150, 104, UP),
    "under": look(UP * (R + 60) - F * 330, UP * (R + 130) + F * 100, 104, UP),
    "deck": look(UP * (R + 420) + F * 20 - S * 230, UP * (R + 330) + F * 40, 104, UP),
    "low": look(run(1.9, 20, 60), run(1.2, 0, 160), 104, W.unit(run(1.9))),
    "far": look(-F * 820 - S * 420 + UP * 620, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Elephants", "membrane": "Walkingtown", "cytoplasm": ("Bailing", "clumps"), "sky": "Steeples"}
FLORA = [
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Starling", "Charge", 5), ("Dryocopus", "Mass", 4), ("Earwig", "Space", 4), ("Harvestman", "Time", 4), ("Poodle", "Space", 4))]
HIVES = []
