"""Miles of stone wall going up hill and down with nothing holding it together, and one gap with sheep in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nothingholding"
SEED = 4045
NAME = "There Is Nothing Holding It Up"
DESCRIPTION = "Nobody used any mortar. Every stone was picked up once, and looked at, and put where it fits. The wall goes straight over everything and all the way round. There is one gap, and every sheep has been told about it."
ORIGIN = {
    "maker": "a great many stones, and somebody who wanted them off the field",
    "today": "a wall that is only good manners",
    "needs": "three men, for two hundred years",
}
G0 = 456.0
H = W.frame([0.26, 0.89, 0.37], [0.78, 0.10, 0.62])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y
S1, S2 = X, Z
R = 462.0

def spot(a, lat, r=1.0):
    return ((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)) * r


def fwd(a, lat=0.0):
    d = spot(a, lat)
    return turned(d, np.cross(UP, d))


def rise(d):
    x, y, z = d @ S1, d @ UP, d @ S2
    h = 66 * math.sin(2.6 * x + 1.1 * y) * math.cos(2.2 * z - 0.6) + 44 * math.sin(3.7 * y - 2.1 * z + 0.8) + 26 * math.sin(5.1 * x + 2.0)
    return R + 74 + h


def lane(k, t):
    """Three walls. They all meet somewhere."""
    if k == 0:
        return spot(t, 0.16 * math.sin(2 * t + 0.4))
    if k == 1:
        return W.unit(spot(0.0, 0.0) * math.cos(t) + W.unit(UP + S2 * 0.35) * math.sin(t))
    return W.unit(spot(1.75, 0.0) * math.cos(t) + W.unit(UP - S1 * 0.30) * math.sin(t))


GAP = 1.05


def wall(w):
    for k in range(3):
        n = 84
        for i in range(n):
            t = math.tau * i / n
            if k == 0 and abs(t - GAP) < 0.075:
                continue
            d0, d1 = lane(k, t), lane(k, t + math.tau / n)
            if k and min(abs(math.asin(max(-1, min(1, lane(k, t) @ UP))) - 0.16 * math.sin(2 * math.atan2(d0 @ S2, d0 @ S1) + 0.4)), 9) < 0.03:
                continue
            p, q = d0 * (rise(d0) + 3), d1 * (rise(d1) + 3)
            v = W.unit(q - p)
            d = W.unit(d0 + d1)
            s = W.unit(np.cross(d, v))
            u = np.cross(v, s)
            L = np.linalg.norm(q - p)
            c = (p + q) / 2
            for h in range(4):
                off = (0.5 if h % 2 else 0.0)
                w.part = "wall"
                hue = (W.BLUE, A, W.BLUE, B)[(i * 3 + h * 5 + k) % 4]
                w.plate(c + v * L * (off - 0.25) + u * (11 + 19 * h), s, W.unit(v + u * 0.06 * math.sin(5 * i + h)), (18, 40 - 5 * h, L * 0.94), hue)
            for m in (-1, 1):                                     # and a row of them standing up on the top
                w.part = "cope"
                w.plate(c + v * L * 0.25 * m + u * 93, W.unit(v + u * 0.25), u, (24, 12, 26), C if (i + m) % 5 == 0 else W.BLUE)


def sheep(w, d, f, K, hue):
    r = rise(d)
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * r
    w.part = "sheep"
    for h, (n, rad) in enumerate(((7, 17), (6, 13))):
        for j in range(n):
            b = math.tau * j / n
            o = f * 1.5 * math.cos(b) + s * math.sin(b)
            w.plate(c + d * (27 + 13 * h) * K + o * rad * K, W.unit(o + d * (0.2 + 0.7 * h)), W.unit(np.cross(d, o)), (17 * K, 9 * K, 17 * K), hue)
    w.plate(c + d * 48 * K, d, f, (18 * K, 8 * K, 32 * K), hue)
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(c + f * x * 15 * K + s * y * 8 * K + d * 7 * K, f, d, (6 * K, 6 * K, 16 * K), B)
    w.plate(c + f * 38 * K + d * 40 * K, f, W.unit(d + f * 0.35), (15 * K, 14 * K, 22 * K), B)
    for y in (-1, 1):
        w.plate(c + f * 34 * K + d * 49 * K + s * y * 13 * K, d, s, (6 * K, 4 * K, 13 * K), C)


def flock(w):
    g = lane(0, GAP)
    side = turned(g, UP)
    for j in range(13):                                           # after you
        e = -0.10 + 0.105 * j
        x = 0.05 * math.sin(2.1 * j) * (0.3 + j / 6)
        f = fwd(GAP)
        d = W.unit(g + side * e + f * x)
        sheep(w, d, -side, 1.35, W.BLUE if j != 4 else C)
    for j in range(26):
        z = 1 - 2 * (j + 0.5) / 26
        b = 2.399963 * j + 0.8
        d = UP * z + (S1 * math.cos(b) + S2 * math.sin(b)) * math.sqrt(1 - z * z)
        if min(np.linalg.norm(d - lane(k, t)) for k in range(3) for t in np.arange(0, 6.3, 0.05)) < 0.13 or np.linalg.norm(d - g) < 0.5:
            continue
        sheep(w, d, S1 * math.sin(j) + S2 * math.cos(1.7 * j), 1.3, W.BLUE if j % 4 else A)


def men(w):
    g = lane(0, GAP)
    f = fwd(GAP)
    side = turned(g, UP)
    for x, y, hat, arms in ((0.17, 0.11, C, (2.7, 2.0)), (-0.19, 0.13, A, (1.6, 1.6))):
        d = W.unit(g + f * x + side * y)
        w.part = "man"
        person(w, d * rise(d), d, turned(d, g - d), (C, B)[x > 0], hat, arms, 1.25)
    d = W.unit(g + f * 0.27 + side * 0.33)                        # and the dog, who does all of it
    ff = turned(d, g - d)
    c = d * rise(d)
    s = np.cross(d, ff)
    w.part = "man"
    w.plate(c + d * 20, d, ff, (17, 17, 52), C)
    w.plate(c + d * 27 + ff * 36, d, ff, (15, 15, 22), W.BLUE)
    w.plate(c + d * 27 - ff * 38, d, W.unit(d * 0.5 - ff), (7, 7, 28), C)
    for m in (-1, 1):
        w.plate(c + d * 40 + ff * 30 + s * m * 8, s, d, (8, 4, 12), C)
        w.plate(c + d * 6 + ff * 18 + s * m * 7, d, ff, (6, 8, 24), W.BLUE)
    for j in range(20):                                           # the ones that are not in it yet
        b = 2.399963 * j
        e = W.unit(g + f * (0.20 + 0.036 * math.sqrt(j) * math.cos(b)) - side * (0.20 - 0.036 * math.sqrt(j) * math.sin(b)))
        w.part = "loose"
        w.plate(e * (rise(e) + 8 + 5 * (j % 3)), W.unit(e + f * 0.4 * math.sin(j)), W.unit(f + side * math.cos(j)), (24, 17, 30), (A, W.BLUE, B)[j % 3])


def hills(w):
    def paint(d, i, h):
        z = rise(d) - R - 74
        near = min(np.linalg.norm(d - lane(k, t)) for k in range(3) for t in np.arange(0, 6.3, 0.09)) < 0.10
        return ("grass", A if z > 46 else C if z < -58 else B if (i + h) % 3 else W.BLUE, not near and (i * 2 + h) % 3 == 0, 0)
    ground(w, rise, 42, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    men(w)
    flock(w)
    wall(w)
    hills(w)
    core(w)
    air.fill(w, "sheep", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cloud")
    land.first(w, "man", "sheep", "loose", "cope", "wall", "grass", "core")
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
    "whole": look(spot(1.9, 0.46, 1170), UP * 20, 104, UP),
    "gap": look(W.unit(lane(0, GAP) - UP * 0.62 + W.unit(np.cross(UP, lane(0, GAP))) * 0.2) * 760, lane(0, GAP) * 590, 104, lane(0, GAP)),
    "along": look(lane(0, 2.2) * (rise(lane(0, 2.2)) + 150), lane(0, 2.75) * (rise(lane(0, 2.75)) + 50), 104, lane(0, 2.4)),
    "meet": look(W.unit(spot(-0.5, 0.35)) * 830, spot(0.05, 0.05, 560), 104, spot(-0.2, 0.2)),
    "low": look(lane(1, 0.75) * (rise(lane(1, 0.75)) + 135) + S1 * 0, lane(1, 1.25) * (rise(lane(1, 1.25)) + 60), 104, lane(1, 1.0)),
    "far": look(-spot(1.9, 0.46, 1170), UP * 0, 104, UP),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Sittinggiant", "cytoplasm": ("Sheepcount", "streams"), "sky": "Intothewind"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Weta", "Time", 4), ("Protoceratops", "Charge", 2), ("Stegosaur", "Space", 2), ("Rootvole", "Time", 3), ("Ankylosaur", "Mass", 2))]
HIVES = []
