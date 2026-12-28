"""Flat green fields at the bottom of what used to be a sea, with a wall of earth all the way round and ships going past above the cows.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "belowthesea"
SEED = 3928
NAME = "The Boats Go By Upstairs"
DESCRIPTION = "You are standing on the bottom of the sea. It is quite all right. There are cows on it. They built a wall out in the water, all the way round, and they put windmills along the top, and the mills lifted the water out, a bucketful at a time, for thirty years. And then there was some mud with a very surprised crab on it. Now it is all fields, as flat as a table, with a ditch round each one and a road as straight as a ruler. If you look up, a ship is going past, over the roof of the school. Nobody looks up. Somebody goes along the wall every night with a lamp, to see if there is a wet place. They find an anchor sometimes, when they are digging potatoes. Everybody can swim here, and they do it with their shoes on, for the certificate."
ORIGIN = {
    "maker": "a wall, and thirty years of buckets",
    "today": "a country with a sea for a ceiling, nearly",
    "needs": "somebody with a lamp",
}
G0 = 456.0
H = W.frame([0.11, 0.98, 0.16], [0.98, -0.13, 0.14])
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


HOLLOW = [(W.unit(X * v[0] + Y * v[1] + Z * v[2]), r) for v, r in (((0.25, 0.93, 0.25), 0.62), ((0.72, -0.30, -0.63), 0.60), ((-0.78, -0.12, 0.62), 0.60), ((0.42, -0.55, 0.72), 0.44), ((-0.50, 0.12, -0.86), 0.46))]
LOW, HIGH = 468.0, 600.0


def inside(d):
    """Which field this is, and how far it is from the wall."""
    b, k = max((r - math.acos(max(-1, min(1, float(d @ u)))), i) for i, (u, r) in enumerate(HOLLOW))
    return b, k


def rise(d):
    b, k = inside(d)
    if b > 0:
        return LOW
    return HIGH + 5 * math.sin(14 * (d @ X) + 3 * math.sin(5 * (d @ Z))) + 3 * math.sin(19 * (d @ Y))


def country(w):
    def paint(d, i, h):
        b, k = inside(d)
        if -0.075 < b < 0.13:
            return None
        if b < 0:
            return ("sea", A if rise(d) > HIGH + 2 else W.BLUE, False, 0)
        u, r = HOLLOW[k]
        x, y = W.tangent_pair(u)
        p, q = (d @ x) * LOW, (d @ y) * LOW
        if abs((p + 1000) % 92 - 46) > 38 or abs(q) < 16:
            return ("ditch", W.BLUE, False, 5)
        return ("field", (C, A, B, C, B)[int((p + 1000) // 92 + (q > 0) * 2) % 5], (i + 2 * h) % 7 == 0, 0)
    ground(w, rise, 36, paint)


def walls(w):
    """Earth, with grass on. It has to be looked at every night."""
    for k, (u, r) in enumerate(HOLLOW):
        x, y = W.tangent_pair(u)
        n = round(math.tau * math.sin(r) * 560 / 62)
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            o = x * math.cos(a) + y * math.sin(a)
            s = np.cross(u, o)
            P = lambda t, R: (u * math.cos(t) + o * math.sin(t)) * R
            if inside(W.unit(P(r + 0.05, 1)))[0] > 0.0:
                continue
            pts = [P(r - 0.125, LOW - 4), P(r - 0.085, LOW + 48), P(r - 0.045, LOW + 98), P(r - 0.005, HIGH + 34)]
            for h, (p, q) in enumerate(zip(pts, pts[1:])):
                v = W.unit(q - p)
                m = np.cross(v, s)
                m = m if m @ u > 0 else -m
                w.part = "wall"
                w.plate((p + q) / 2, m, v, (math.tau * math.sin(r - 0.1) * 540 / n * 0.97, 12, np.linalg.norm(q - p) * 0.96), B if h % 2 == 0 else W.BLUE)
            w.part = "top"
            c = P(r + 0.022, HIGH + 37)
            w.plate(c, W.unit(c), s, (34, 10, math.tau * math.sin(r) * 610 / n * 0.96), C)
            w.part = "wall"
            c = P(r + 0.062, HIGH + 16)
            w.plate(c, W.unit(W.unit(c) + o * 0.9), s, (42, 10, math.tau * math.sin(r + 0.05) * 610 / n * 0.96), W.BLUE)


def mill(w, c, u, f, K, hue, turn):
    s = np.cross(u, f)
    for h in range(4):
        r = (33, 28, 24, 20)[h] * K
        for j in range(7):
            a = math.tau * j / 7
            e = f * math.cos(a) + s * math.sin(a)
            w.part = "mill"
            w.plate(c + u * (15 + 30 * h) * K + e * r, W.unit(e + u * 0.14), u, (math.tau * r / 7 * 0.98, 7, 29 * K), hue if h % 2 == 0 else W.BLUE)
    w.part = "cap"
    for z in (-1, 1):
        w.plate(c + u * 134 * K + s * z * 11 * K, W.unit(s * z + u * 0.8), f, (27 * K, 7, 46 * K), C if hue != C else B)
    hub = c + u * 121 * K + f * 34 * K
    for j in range(4):
        a = turn + math.pi / 2 * j
        v = s * math.cos(a) + u * math.sin(a)
        o = np.cross(f, v)
        w.part = "sail"
        w.plate(hub + v * 57 * K, f, v, (6 * K, 6 * K, 108 * K), W.BLUE)
        for h in range(2):
            w.plate(hub + v * (42 + 44 * h) * K + o * 13 * K, W.unit(f + o * 0.2), v, (19 * K, 4 * K, 41 * K), C if hue != C else A)


def mills(w):
    for k, (u, r) in enumerate(HOLLOW):
        x, y = W.tangent_pair(u)
        n = 6 if r > 0.5 else 4
        for i in range(n):
            a = math.tau * i / n + 0.35 + k
            o = x * math.cos(a) + y * math.sin(a)
            d = W.unit(u * math.cos(r + 0.022) + o * math.sin(r + 0.022))
            if inside(W.unit(u * math.cos(r + 0.06) + o * math.sin(r + 0.06)))[0] > 0:
                continue
            f = W.unit(-o + d * (o @ d))
            mill(w, d * (HIGH + 43), d, f, 1.15, (A, B, A)[i % 3], 0.4 * i + 0.2)


def ship(w, d, f, K, hue, k):
    s = np.cross(d, f)
    c = d * (HIGH + 8)
    P = lambda x, y, z: c + (f * x + d * y + s * z) * K
    w.part = "ship"
    for z in (-1, 1):
        for i in range(4):
            x = -66 + 44 * i
            b = (22, 26, 25, 12)[i]
            w.plate(P(x, 15, z * b), W.unit(s * z - d * 0.35 + f * (0.6 if i == 3 else 0)), W.unit(f - s * z * (0.6 if i == 3 else 0)), (36 * K, 7, 45 * K), hue)
    w.plate(P(-88, 15, 0), f, s, (36 * K, 7, 40 * K), hue)
    w.plate(P(-8, 28, 0), d, f, (44 * K, 6, 140 * K), W.BLUE)
    for i, (x, H) in enumerate(((-42, 128), (28, 142))):
        w.part = "mast"
        w.plate(P(x, 28 + H / 2, 0), s, d, (6 * K, 6 * K, H * K), W.BLUE)
        for h in range(3):
            w.part = "canvas"
            w.plate(P(x + 10, 52 + 34 * h, 0), W.unit(f + d * 0.15), s, (31 * K, 5, (78 - 15 * h) * K), C if hue != C else A)


def ships(w):
    spots = []
    for v in W.fibonacci(70):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        b, k = inside(d)
        if b < -0.17 and all(d @ p < 0.90 for p in spots):
            spots.append(d)
    for i, d in enumerate(spots[:10]):
        u = HOLLOW[inside(d)[1]][0]
        f = W.unit(np.cross(d, u))
        ship(w, d, f, 1.15, (B, C, A)[i % 3], i)


def village(w):
    for k, (u, r) in enumerate(HOLLOW):
        x, y = W.tangent_pair(u)
        m = 9 if r > 0.5 else 5
        for i in range(m):
            p, q = 92 * (i % 3 - 1) + 46 * (i // 3 % 2), (-104, 104, 190, -190)[i // 3 + (1 if m == 5 else 0) * 0]
            d = W.unit(u * LOW + x * p + y * q * (0.7 if r < 0.5 else 1))
            f = W.unit(x - d * (x @ d))
            s = np.cross(d, f)
            c = d * (LOW + 8)
            if i % 4 == 3:                                        # cows
                for g in range(2):
                    z = c + s * 38 * (g - 0.5) * 2
                    w.part = "cow"
                    w.plate(z + d * 26, d, f, (19, 20, 42), W.BLUE if g else C)
                    w.plate(z + d * 32 + f * 28, f, s, (13, 13, 13), W.BLUE)
                    for a in (-14, 14):
                        w.plate(z + d * 8 + f * a, f, d, (14, 5, 15), W.BLUE)
                continue
            w.part = "house"
            hue = (C, B, A)[(i + k) % 3]
            H = 38
            for z in (-1, 1):
                w.plate(c + s * z * 21 + d * H / 2, s, f, (H * 0.96, 7, 60), hue)
                w.plate(c + f * z * 28 + d * H / 2, f, s, (H * 0.96, 7, 34), hue)
                w.part = "roof"
                w.plate(c + s * z * 14 + d * (H + 15), W.unit(s * z + d), f, (40, 6, 66), W.BLUE if hue == B else B)
                w.part = "house"
        w.part = "people"                                         # with a lamp
        o = x
        d = W.unit(u * math.cos(r - 0.10) + o * math.sin(r - 0.10))
        person(w, d * (LOW + 44), d, -o, A, B, (1.4, 0.3), 0.8)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    village(w)
    mills(w)
    ships(w)
    walls(w)
    country(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="shell")
    land.first(w, "people", "cow", "canvas", "mast", "sail", "cap", "mill", "ship", "roof", "house", "top", "wall", "ditch", "field", "sea", "core")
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
    "whole": look(eye(0.6, 960, 400), Y * 30, 106, Y),
    "bottom": look(HOLLOW[0][0] * 520 - W.tangent_pair(HOLLOW[0][0])[0] * 190, HOLLOW[0][0] * 580 + W.tangent_pair(HOLLOW[0][0])[0] * 240, 106, HOLLOW[0][0]),
    "over": look(HOLLOW[1][0] * 960 + W.tangent_pair(HOLLOW[1][0])[0] * 260, HOLLOW[1][0] * 500, 100, W.tangent_pair(HOLLOW[1][0])[1]),
    "wall": look(W.unit(HOLLOW[2][0] * math.cos(0.42) + W.tangent_pair(HOLLOW[2][0])[1] * math.sin(0.42)) * 700, W.unit(HOLLOW[2][0] * math.cos(0.60) - W.tangent_pair(HOLLOW[2][0])[0] * math.sin(0.60)) * 640, 106, HOLLOW[2][0]),
    "ship": look(W.unit(HOLLOW[0][0] - HOLLOW[4][0] * 0.0 + Y * 0.2 - X * 0.9) * 800, W.unit(HOLLOW[0][0] - X * 0.4) * 620, 104, Y),
    "far": look(eye(3.3, 960, -420), Y * 0, 106, Y),
}
PARTS = {"nucleus": "Village", "membrane": "Whereistherestofme", "cytoplasm": ("Luck", "streams"), "sky": "Longears"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tridacna", "Space", 4), ("BoxJelly", "Time", 4), ("Octopus", "Mass", 4), ("EagleRay", "Charge", 2), ("Cyanea", "Space", 4))]
HIVES = []
