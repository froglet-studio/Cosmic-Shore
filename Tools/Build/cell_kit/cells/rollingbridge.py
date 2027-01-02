"""A footbridge that curls itself up into a ring on one bank when a boat wants to come past.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rollingbridge"
SEED = 4062
NAME = "It Curls Up and Waits"
DESCRIPTION = "Eight pieces, and it rolls until its two ends touch. Then the boat goes past, and it lies down again."
ORIGIN = {
    "maker": "a canal with somebody on each side of it",
    "today": "eight pieces of bridge, and a ram between every two",
    "needs": "a boat",
}
G0 = 456.0
H = W.frame([0.20, 0.92, 0.33], [0.90, 0.02, -0.44])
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


UP = Y                                                            # the canal goes right round, along S1
S1, S2 = X, Z
R = 486.0
BANK = 0.295
SEG = 43.0
N = 8                                                             # eight bridges, each a bit further on than the last


def at(t, y=0.0, r=1.0):
    d = (UP * math.cos(t) + S1 * math.sin(t)) * math.cos(y) + S2 * math.sin(y)
    return W.unit(d) * r


def away(d):
    return math.atan2(d @ S1, d @ UP), math.asin(max(-1.0, min(1.0, d @ S2)))


def rise(d):
    t, y = away(d)
    return R - 40 if abs(y) < BANK else R


def bridge(w, k):
    """It starts to go at one end, and it does not stop until it has got hold of its own tail."""
    q = k / (N - 1)
    t = math.tau * k / N + 0.12
    m = -1 if k % 2 else 1
    d0 = at(t)
    v = turned(d0, at(t + 0.01) - d0)                             # along the water
    a0 = at(t, -m * (BANK + 0.01))
    p = a0 * (R + 12)
    f = turned(a0, S2 * m)
    flat = 2 * BANK / 8                                           # lying down, it follows the ground
    ang = 0.0
    hue = (C, A)[k % 2]
    bend = (math.tau / 8) * q
    e, u = f, a0
    for i in range(8):
        turn = bend * (1.0 if i else 0.5) - flat * (1 - q) * (1.0 if i else 0.5)
        e, u = e * math.cos(turn) + u * math.sin(turn), u * math.cos(turn) - e * math.sin(turn)
        c = p + e * SEG / 2
        w.part = "deck"
        for x in (-1, 1):
            w.plate(c + v * x * 21, u, e, (39, 8, SEG * 0.90), hue if (i + (x > 0)) % 2 else W.BLUE)
        w.part = "rail"
        for x in (-1, 1):
            top = SEG * 0.84 * (1 - 0.80 * math.sin(min(1.0, q) * math.pi / 8 * 1.0) - 0.34 * q)
            w.plate(c + v * x * 46 + u * 31, v, e, (6, 6, max(9, top)), B)
            w.plate(c + v * x * 46 + u * 15, v, u, (9, 6, 24), B)
            if i and q < 0.99:                                    # the ram that does it
                w.plate(p + v * x * 53 + u * 13, v, W.unit(u + e * 0.2), (7, 9, 24 + 10 * q), W.BLUE)
        p = p + e * SEG
    w.part = "stand"
    w.plate(a0 * (R + 2) - f * 36, a0, v, (62, 12, 118), W.BLUE)
    if q < 0.2:                                                   # quick, while it is down
        for j in range(4):
            y = m * (-0.21 + 0.14 * j)
            d = at(t, y)
            w.part = "person"
            person(w, d * (R + 19), d, turned(d, S2 * (1 if j % 2 else -1)), (A, B)[j % 2], C, (0.5, 2.6), 0.85)
    for x in (-1, 1):                                             # and everybody who has just missed it
        for j in range(3):
            d = at(t + 0.10 + 0.075 * j, x * (BANK + 0.045 + 0.03 * (j % 2)))
            w.part = "person"
            person(w, d * (R + 5), d, turned(d, -S2 * x), (B, C, A)[(j + k) % 3], (C, A, B)[(j + k) % 3], (2.7, 2.7) if (j + k) % 3 == 0 else (0.5, 1.3), 0.9)


def boat(w, t, y, hue, way):
    d = at(t, y)
    f = turned(d, (at(t + 0.01, y) - d) * way)
    s = np.cross(d, f)
    c = d * (R - 34)
    w.part = "boat"
    for x in range(4):
        for m in (-1, 1):
            w.plate(c + f * (x - 1.5) * 44 + s * m * 27 + d * 14, W.unit(s * m - d * 0.2), f, (30, 7, 42), hue)
        w.plate(c + f * (x - 1.5) * 44 + d * 27, d, f, (44, 6, 42), W.BLUE)
    for m in (-1, 1):
        w.plate(c + f * 104 + s * m * 14 + d * 15, W.unit(s * m + f * 0.55), W.unit(f - s * m * 0.55), (30, 7, 42), hue)
        w.plate(c - f * 12 + s * m * 19 + d * 46, s, f, (28, 6, 84), A if hue != A else C)
    w.plate(c - f * 12 + d * 63, d, f, (46, 6, 92), hue)
    w.plate(c - f * 42 + d * 82, f, d, (11, 11, 30), B)
    w.part = "person"
    person(w, c - f * 78 + d * 28, d, f, B, C, (2.8, 1.0), 0.85)


def canal(w):
    n = 54
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        for m in (-1, 1):
            d = at(t, m * BANK)
            f = turned(d, at(t + 0.01, m * BANK) - d)
            w.part = "quay"
            w.plate(d * (R - 20), S2, f, (40, 12, math.tau * R * math.cos(BANK) / n * 0.95), B if i % 3 else W.BLUE)
            if i % 3 == 0:
                w.part = "post"
                w.plate(d * (R + 19) + S2 * m * 9, S2, d, (11, 11, 28), C)
    for k in range(N):
        t = math.tau * k / N + 0.12
        if k >= 3:
            boat(w, t + 0.03 - 0.30 * (k == 3), 0.0 if k > 4 else 0.07, (C, B, A)[k % 3], 1)
        else:
            boat(w, t - 0.36, 0.05, (A, C, B)[k % 3], 1)


def house(w, d, f, hue, H, wd=84):
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (R + 3)
    n = max(2, round(H / 46))
    for h in range(n):
        z = 24 + 46 * h
        for m in (-1, 1):
            w.part = "house"
            w.plate(c + f * m * 38 + d * z, f, s, (44, 8, wd), hue if h % 2 == 0 else W.BLUE)
            w.plate(c + s * m * (wd / 2 + 3) + d * z, s, f, (44, 8, 68), hue)
        for x in (-1, 1):
            w.part = "window"
            w.plate(c + f * 45 + s * x * wd * 0.25 + d * z, f, d, (18, 5, 25), C if hue != C else A)
    w.part = "roof"
    for m in (-1, 1):
        w.plate(c + f * m * 23 + d * (46 * n + 26), W.unit(d + f * m * 0.9), s, (60, 8, wd + 12), B if hue != B else A)


def town(w):
    for m in (-1, 1):
        for k in range(24):
            t = math.tau * (k + 0.5 * (m > 0)) / 24
            house(w, at(t, m * 0.63), -S2 * m, (A, C, B, W.BLUE)[(k * 3 + (m > 0)) % 4], 92 + 46 * ((k * 5) % 3))
        for k in range(13):
            d = at(math.tau * k / 13, m * 0.95)
            house(w, d, -S2 * m, (B, A, C)[k % 3], 92)

    def paint(d, i, h):
        t, y = away(d)
        if abs(y) < BANK:
            return ("water", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("street", W.BLUE if (i + h) % 2 else B, abs(y) > 0.42 and (i * 5 + h) % 6 == 0, 0)
    ground(w, rise, 42, paint)


def bridges(w):
    for k in range(N):
        bridge(w, k)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    bridges(w)
    canal(w)
    town(w)
    core(w)
    air.fill(w, "cog", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "person", "rail", "deck", "stand", "boat", "post", "quay", "window", "roof", "house", "water", "street", "core")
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
    "whole": look(UP * 1010 + S2 * 640, UP * 260 + S2 * 40, 104, UP),
    "flat": look(at(-0.32, 0.10, 640), at(0.10, 0.0, 505), 104, at(0.0)),
    "half": look(at(math.tau * 4 / 8 - 0.42, 0.06, 620), at(math.tau * 4 / 8 + 0.12, 0.0, 545), 104, at(math.tau * 4 / 8)),
    "curled": look(at(math.tau * 7 / 8 + 0.55, 0.05, 590), at(math.tau * 7 / 8 + 0.12, 0.16, 545), 104, at(math.tau * 7 / 8 + 0.3)),
    "water": look(at(math.tau * 5 / 8 - 0.38, -0.10, 500), at(math.tau * 5 / 8 + 0.2, 0.0, 560), 104, at(math.tau * 5 / 8)),
    "far": look(-UP * 960 - S2 * 560 + S1 * 240, -UP * 200, 104, S1),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Justthefringe", "cytoplasm": ("Backwardsonpurpose", "even"), "sky": "Harbour"}
FLORA = [
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Platypus", "Charge", 3), ("Physalia", "Time", 4), ("Caddis", "Mass", 4), ("Tursiops", "Space", 2), ("Hydrochoerus", "Space", 4))]
HIVES = []
