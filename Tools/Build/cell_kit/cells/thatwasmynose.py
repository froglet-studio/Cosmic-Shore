"""Hundreds of people in coloured hats swimming across the sea from one country to another, all at the same time.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thatwasmynose"
SEED = 4094
NAME = "That Was My Nose"
DESCRIPTION = "A swimming race over a narrow bit of sea, with canoes at the sides, ferries waiting for them to finish, and one person going the wrong way."
ORIGIN = {
    "maker": "a bit of sea that is only four miles across",
    "today": "one whistle, and no lanes at all",
    "needs": "nine hundred people in hats",
}
G0 = 456.0
H = W.frame([0.23, 0.93, 0.29], [0.88, 0.02, 0.47])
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


UP = Y                                                            # they are going over the top, along S1
S1, S2 = X, Z
R = 470.0


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def swell(d):
    t, y = away(d)
    return 15 * math.sin(7 * t + 1.6 * math.sin(4 * y)) + 7 * math.sin(11 * y - 5 * t)


def swimmer(w, d, f, col, k, K=1.0):
    s = np.cross(d, f)
    c = d * (R + 3 + swell(d))
    q = k % 4
    w.part = "swimmer"
    w.plate(c + f * 26 * K + d * 7 * K, d, f, (17 * K, 15 * K, 18 * K), col)
    w.plate(c - f * 4 * K + d * 2 * K, d, f, (25 * K, 9 * K, 40 * K), W.BLUE)
    m = 1 if q % 2 else -1
    if q < 2:                                                     # one arm coming over
        v = W.unit(f * 0.6 + d * 0.9 + s * m * 0.3)
        w.plate(c + f * 8 * K + s * m * 15 * K + v * 17 * K, s, v, (11 * K, 9 * K, 32 * K), C)
        v = W.unit(f * 0.95 - d * 0.35)
        w.plate(c + f * 26 * K + s * m * 20 * K + d * 27 * K + v * 11 * K, s, v, (10 * K, 8 * K, 28 * K), C)
    else:
        w.plate(c + f * 34 * K + s * m * 15 * K + d * 3 * K, d, f, (11 * K, 8 * K, 36 * K), C)
    w.part = "splash"
    for j in range(2):
        g = 2.4 * k + 2 * j
        v = W.unit(d + s * 0.7 * math.cos(g) - f * 0.4)
        w.plate(c - f * (38 + 6 * j) * K + v * (12 + 6 * j) * K, np.cross(v, f), v, (9, 6, 17), W.BLUE)


GOT = []


def race(w):
    GOT.clear()
    k = 0
    for i in range(1500):                                         # there were lanes, on the leaflet
        z = (i * 0.618034) % 1.0
        x = 2 * ((i * 0.754878) % 1.0) - 1
        t = -0.98 + 1.98 * z
        wide = 0.33 - 0.17 * z + 0.05 * math.sin(5 * z + 1)
        d = at(t, x * wide + 0.06 * math.sin(3 * t))
        if any(np.linalg.norm(d - g) < 0.150 for g in GOT):
            continue
        GOT.append(d)
        f = turned(d, at(t + 0.05, x * wide * 0.92 + 0.06 * math.sin(3 * t + 0.15)) - d)
        if k == 31:                                               # she is having a lovely time
            f = -f
        swimmer(w, d, f, C if k % 9 else B, k, 1.55)
        k += 1


def boats(w):
    for k in range(8):                                            # come back this way a bit, please
        m = -1 if k % 2 else 1
        t = -0.75 + 0.22 * k
        d = at(t, m * (0.52 - 0.03 * k) + 0.06 * math.sin(3 * t))
        f = turned(d, at(t + 0.1, 0) - at(t, 0))
        s = np.cross(d, f)
        c = d * (R + 6 + swell(d))
        for i in range(5):
            x = 13 * (1 - 0.17 * (i - 2) ** 2)
            for e in (-1, 1):
                w.part = "canoe"
                w.plate(c + f * (i - 2) * 27 + s * e * x + d * 9, W.unit(s * e + d * 0.2), f, (17, 5, 26), B if k % 3 else A)
        w.part = "person"
        person(w, c + d * 3, d, f, A if k % 3 else B, C, (1.7, 2.3), 0.52)
        w.part = "paddle"
        w.plate(c + d * 48 + f * 15, f, W.unit(s + d * 0.55), (5, 5, 104), W.BLUE)
        for e in (-1, 1):
            w.plate(c + d * 48 + f * 15 + W.unit(s + d * 0.55) * e * 60, f, W.unit(s + d * 0.55), (15, 4, 22), C)
    for k, (t, y) in enumerate(((0.10, 0.86), (-0.30, -0.88))):   # two ferries, and nobody on them is allowed to hoot
        d0 = at(t, y)
        g = turned(d0, S1 * (1 if k else -1))

        def P(v, x, z):
            e = W.unit(d0 * R + g * v)
            return e * (R + 4 + z) + np.cross(d0, g) * x, e, turned(e, g)
        n = 9
        for i in range(n):
            v = (i - 4) * 33
            x = 46 * min(1.0, 0.5 + 0.16 * min(i, n - 1 - i) * 1.3)
            for e in (-1, 1):
                q, u, f = P(v, e * x, 24)
                w.part = "ferry"
                w.plate(q, W.unit(np.cross(u, f) * e - u * 0.12), f, (44, 8, 31), (C, A)[k])
            q, u, f = P(v, 0, 47)
            w.plate(q, u, f, (2 * x, 7, 31), W.BLUE)
            if 1 < i < 7:
                for h in range(2):
                    for e in (-1, 1):
                        q, u, f = P(v, e * (34 - 6 * h), 64 + 30 * h)
                        w.plate(q, np.cross(u, f), f, (26, 7, 31), W.BLUE if (i + h) % 2 else B)
                    q, u, f = P(v, 0, 81 + 30 * h)
                    w.plate(q, u, f, (74 - 12 * h, 6, 31), (A, C)[k] if h else W.BLUE)
        q, u, f = P(-24, 0, 142)
        w.part = "funnel"
        w.plate(q, f, u, (26, 34, 52), B)
        w.plate(q + u * 16, f, u, (28, 36, 13), C)
        for j in range(5):
            q, u, f = P(-100 + 50 * j, 54 if False else (42 if k else -42), 50)
            w.part = "person"
            person(w, q, u, -np.cross(d0, g) * (1 if not k else -1), (A, B, C)[j % 3], (C, A, B)[j % 3], (2.6, 0.7), 0.42)


def shores(w):
    for e in (-1, 1):
        for k in range(26):
            y = -0.62 + 1.24 * ((k * 0.618) % 1.0)
            t = e * (1.20 + 0.07 * (k % 3))
            d = at(t, y)
            f = turned(d, (UP if k % 4 else -UP) * 1.0 + S2 * 0.1)
            w.part = "person"
            person(w, d * (R + 15), d, f, (A, C, B)[k % 3], (B, A, C)[k % 3], ((2.7, 2.7), (0.6, 2.5), (1.5, 1.5))[k % 3], 0.66)
        for j in range(6):                                        # start. Finish. It is the same banner
            for m in (-1, 1):
                d = at(e * 1.13, m * 0.34)
                w.part = "post"
                w.plate(d * (R + 26 + 33 * j), S1, d, (13, 13, 31), W.BLUE if j % 2 else C)
        for x in range(9):
            d = at(e * 1.13, 0.34 * (x - 4) / 4.4)
            w.part = "banner"
            w.plate(d * (R + 222), turned(d, S1), np.cross(d, turned(d, S1)), (46, 7, 34), (C, A)[x % 2])
        for k in range(12):                                       # towels, and thermos flasks
            d = at(e * (1.46 + 0.10 * (k % 2)), -0.55 + 0.1 * k)
            f = turned(d, UP)
            w.part = "towel"
            w.plate(d * (R + 17), d, f, (28, 5, 52), (A, C, B)[k % 3])

    def rise(d):
        t, y = away(d)
        if abs(t) < 1.12:
            return R + swell(d) - 7
        return R + 10 if abs(t) < 2.4 else R + 10 + 70 * max(0.0, math.cos(3 * y)) * math.sin(math.pi * (abs(t) - 2.4) / 1.48) if abs(t) < 3.14 else R

    def paint(d, i, h):
        t, y = away(d)
        if abs(t) < 1.12:
            z = swell(d)
            return ("sea", A, False, 0)
        if abs(t) < 1.62:
            return ("beach", W.BLUE, False, 0)
        return ("land", (B, W.BLUE, C, W.BLUE)[int(4 * abs(t) + 0.8 * math.sin(5 * y)) % 4], (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    boats(w)
    race(w)
    shores(w)
    core(w)
    air.fill(w, "hat", "flags", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="duck")
    land.first(w, "person", "paddle", "swimmer", "canoe", "funnel", "ferry", "post", "banner", "towel", "splash", "sea", "beach", "land", "core")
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
    "whole": look(at(0.15, 0.62, 1090), at(0.0, 0.0, 480), 104, UP),
    "among": look(at(-0.80, -0.03, 590), at(-0.1, 0.0, 490), 104, at(-0.4)),
    "front": look(at(0.98, 0.02, 580), at(0.3, 0.03, 480), 104, at(0.6)),
    "over": look(at(-0.60, 0.0, 830), at(0.05, 0.0, 470), 104, at(0.3)),
    "ferry": look(at(0.42, 0.62, 640), at(0.05, 0.66, 540), 104, at(0.2, 0.7)),
    "far": look(-UP * 200 - S1 * 900 + S2 * 560, UP * 60, 104, UP),
}
PARTS = {"nucleus": "Anchors", "membrane": "Hares", "cytoplasm": ("Backflip", "streams"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tursiops", "Space", 2), ("EagleRay", "Charge", 2), ("Shark", "Time", 2), ("Delphinapterus", "Mass", 2), ("FeatherStar", "Charge", 4))]
HIVES = []
