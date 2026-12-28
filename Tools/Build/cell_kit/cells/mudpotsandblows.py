"""Small grey mountains, up to your knees, that burp.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mudpotsandblows"
SEED = 3952
NAME = "Excuse Me"
DESCRIPTION = "Mud volcanoes, dozens of small grey cones that bubble cold mud and gas, with cracked mud running down."
ORIGIN = {
    "maker": "something it ate",
    "today": "a volcano, for people who are nervous of volcanoes",
    "needs": "to be excused",
}
G0 = 456.0
H = W.frame([0.15, 0.96, -0.22], [0.95, -0.19, 0.24])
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


HILLS = [(c, (300, 96, 150, 72, 205, 118, 84)[i % 7]) for i, c in enumerate(W.fibonacci(30))]


def rise(d):
    return 467 + 3 * math.sin(8 * (d @ X) + 1) * math.sin(7 * (d @ Z))


def cone(w, k):
    """Grey, and cold, and about as dangerous as a pudding."""
    c, H = HILLS[k]
    x, y = W.tangent_pair(c)
    R, r = 0.60 * H + 26, 0.13 * H + 19
    m = max(2, round(H / 40))
    hue = (C, B, B)[k % 3]
    n = max(8, round(math.tau * (R + r) / 2 / 38))
    runs = [math.floor(n * (0.13 + 0.38 * j)) % n for j in range(1 + (H > 100) + (H > 200))]
    for h in range(m):
        t = (h + 0.5) / m
        q = r + (R - r) * (1 - t) ** 1.35
        slope = (R - r) * 1.35 * (1 - t) ** 0.35 / H
        for i in range(n):
            a = math.tau * i / n
            o = x * math.cos(a) + y * math.sin(a)
            wet = i in runs and t > 0.12
            w.part = "run" if wet else "cone"
            v = W.unit(c - o * slope)
            w.plate(c * (464 + H * t) + o * (q + 5 * wet), W.unit(o + c * slope), v, (math.tau * q / n * 0.94, 9 + 5 * wet, H / m * math.hypot(1, slope) * 0.95), A if wet else (hue if h % 2 == 0 else W.BLUE))
    top = c * (464 + H)
    s = k % 4                                                     # nearly, nearly, there it goes, oh
    b = r * (0.72, 0.95, 1.12, 0)[s]
    if b:
        for g in range(3):
            t = 0.22 + 0.47 * g
            for i in range(8 - 2 * g):
                a = math.tau * i / (8 - 2 * g)
                o = W.unit((x * math.cos(a) + y * math.sin(a)) * math.cos(t) + c * math.sin(t))
                w.part = "bubble"
                w.plate(top + o * b + c * 4, o, W.unit(np.cross(c, o)), (b * 0.44, 6, math.tau * b * math.cos(t) / (8 - 2 * g) * 0.92), A)
        w.plate(top + c * (b + 4), c, x, (b * 0.42, 6, b * 0.42), W.BLUE)
    else:
        for i in range(9):
            a = 2.39996 * i
            o = W.unit((x * math.cos(a) + y * math.sin(a)) * 0.55 + c)
            L = r * (1.2 + 0.5 * (i % 4))
            w.part = "blob"
            w.plate(top + o * L, o, W.tangent_pair(o)[0], (15, 13, 15), A if i % 3 else C)
            w.plate(top + o * (L + 20), o, W.tangent_pair(o)[0], (8, 11, 8), A)


def cones(w):
    for k in range(len(HILLS)):
        cone(w, k)


def visitors(w):
    """They have come with a picnic, and an umbrella, which is up."""
    for k, i in enumerate((3, 9, 12, 20, 26)):
        c, H = HILLS[i]
        x, y = W.tangent_pair(c)
        a = 1.1 * k + 0.4
        o = x * math.cos(a) + y * math.sin(a)
        d = W.unit(c * 470 + o * (0.60 * H + 84))
        f = W.unit(-o - d * (-o @ d))
        s = np.cross(d, f)
        p = d * (rise(d) + 5)
        w.part = "people"
        person(w, p - s * 22, d, f, (C, B, C, B, C)[k], W.BLUE, (2.4, 0.5) if k % 2 else (0.6, 0.6), 0.95)
        if k % 2 == 0:
            m = p + s * 40
            w.part = "umbrella"
            w.plate(m + d * 55, s, d, (6, 6, 108), W.BLUE)
            w.plate(m + d * 118, d, s, (42, 6, 42), C)
            for j in range(4):
                e = s * math.cos(math.tau * j / 4) + f * math.sin(math.tau * j / 4)
                w.plate(m + d * 106 + e * 38, W.unit(d + e * 0.75), e, (62, 5, 28), A)
            w.part = "rug"
            w.plate(p + d * 9 - s * 96, d, f, (70, 5, 86), B)
    for i in range(44):
        d = dirn(2.39996 * i + 0.5, math.asin(1 - 2 * (i + 0.5) / 44))
        if max(d @ c - math.cos((0.60 * H + 44) / 470) for c, H in HILLS) > 0:
            continue
        w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def mud(w):
    """It dried last week, so it has cracked."""
    pts = W.fibonacci(620)
    for i, d in enumerate(pts):
        near = max(range(len(HILLS)), key=lambda k: d @ HILLS[k][0] + HILLS[k][1] * 0.0004)
        a = math.acos(min(1, d @ HILLS[near][0])) * 470
        if a < 0.60 * HILLS[near][1] - 4:
            continue
        w.part = "mud"
        w.plate(d * rise(d), d, W.tangent_pair(d)[0], (53, 9, 53), (C, W.BLUE, B, W.BLUE, C)[near % 5])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    visitors(w)
    cones(w)
    mud(w)
    core(w)
    air.fill(w, "pot", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="drop")
    land.first(w, "people", "umbrella", "rug", "bubble", "blob", "run", "cone", "mud", "core")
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
    "whole": look(HILLS[7][0] * 1060 + Y * 320, HILLS[7][0] * 300, 106, Y),
    "burp": look(W.unit(HILLS[7][0] + W.tangent_pair(HILLS[7][0])[0] * 0.40) * 820, HILLS[7][0] * 730, 104, HILLS[7][0]),
    "picnic": look(W.unit(HILLS[12][0] + W.tangent_pair(HILLS[12][0])[1] * 0.62) * 600, HILLS[12][0] * 540, 106, HILLS[12][0]),
    "between": look(W.unit(HILLS[14][0] + HILLS[17][0] + HILLS[9][0]) * 560, HILLS[14][0] * 640, 110, HILLS[17][0]),
    "over": look(HILLS[21][0] * 960 + X * 60, HILLS[21][0] * 600 + Z * 200, 106, Y),
    "far": look(-HILLS[7][0] * 1060 - Y * 240, Y * 0, 104, Y),
}
PARTS = {"nucleus": "Peaks", "membrane": "Stalactites", "cytoplasm": ("Ash", "clumps"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Space", 4), ("Rupicola", "Time", 4), ("Kentrosaurus", "Mass", 2), ("Hylobates", "Charge", 4), ("Styracosaurus", "Charge", 2))]
HIVES = []
