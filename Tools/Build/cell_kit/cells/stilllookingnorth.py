"""Enormous white balls standing in the snow at the top of the world, each with something inside going round and round and looking north.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stilllookingnorth"
SEED = 4240
NAME = "Nothing Has Come Over Yet"
DESCRIPTION = "Enormous white balls standing in the snow at the top of the world, each with something inside going round and round and looking north. They were put there in case anything came over. Nothing has come over for sixty years, apart from geese, and once it was the moon, and everybody got out of bed. There is a tunnel between them so that you do not have to put your coat on. One of them has a table tennis table."
ORIGIN = {
    "maker": "two countries that did not trust each other",
    "today": "snow, and nothing else for six hundred miles",
    "needs": "somebody to sit up all night with a flask",
}
G0 = 456.0
H = W.frame([0.94, 0.22, 0.26], [0.02, 0.94, 0.33])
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
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    return R + min(1.0, max(0.0, (q - 0.45) / 0.3)) * 10 * math.sin(9 * d @ F + 4 * math.sin(3 * d @ S + d @ UP))


def bubble(w, c, d, f, r, n, open_, hue, some):
    # a very big ball, with a slice out
    s = np.cross(d, f)
    size = math.sqrt(4 * math.pi / n) * r
    w.part = "dome"
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = 2.399963 * i
        v = d * z + (f * math.cos(a) + s * math.sin(a)) * math.sqrt(1 - z * z)
        if z < -0.72 or (v @ f > open_ and abs(v @ s) < 0.62):
            continue
        g = turned(v, d if abs(z) < 0.9 else f)
        w.plate(c + v * r, v, g, (size * 0.86, 8, size * 0.86), hue if some and i % some == 0 else W.BLUE)


def dish(w, c, d, f, r):
    # round and round, all night
    s = np.cross(d, f)
    u = np.cross(f, s)
    w.part = "dish"
    for ring, (x, m) in enumerate(((0.28, 5), (0.72, 10))):
        for j in range(m):
            a = math.tau * (j + 0.5 * ring) / m
            o = s * math.cos(a) + u * math.sin(a)
            w.plate(c + o * r * x + f * r * 0.42 * x * x, W.unit(f - o * 0.75 * x), o, (math.tau * x * r / m * 0.86, 7, r * 0.42), C)
    w.part = "horn"
    for j in range(3):
        a = math.tau * j / 3 + 0.5
        o = s * math.cos(a) + u * math.sin(a)
        stick(w, c + o * r * 0.8 + f * r * 0.34, c + f * r * 0.95, 6, 6, B)
    w.plate(c + f * r * 1.0, f, d, (r * 0.22, r * 0.2, r * 0.22), B)


PLACES = [(math.tau * i / 5 + 0.35, 0.92) for i in range(5)] + [(math.tau * i / 6, 1.62) for i in range(6)] + [(math.tau * i / 4 + 0.5, 2.30) for i in range(4)] + [(0.0, 3.0)]


def biggest(w):
    c = UP * (R + 128)
    f = W.unit(F + S * 0.5)
    bubble(w, c, UP, f, 150, 150, 0.52, A, 9)
    dish(w, c + UP * 22 - f * 34, UP, W.unit(f + UP * 0.22), 84)
    w.part = "stand"
    for h in range(3):
        hoop(w, UP * (R + 18 + 30 * h), UP, F, 30 - 5 * h, 8, 28, 8, (B,))
    s = np.cross(UP, f)
    for m in (-1, 1):                                             # that is the flask
        person(w, UP * (R + 6) + f * 78 + s * m * 56, UP, W.unit(f - s * m * 0.3), A if m > 0 else B, C, (0.5, 1.5), 0.95)
    w.part = "table"
    w.plate(UP * (R + 44) + f * 40 + s * 74, UP, f, (46, 7, 78), A)
    for x in (-1, 1):
        w.plate(UP * (R + 22) + f * (40 + x * 24) + s * 74, f, UP, (36, 7, 34), W.BLUE)


def others(w):
    for i, (a, r) in enumerate(PLACES):
        d = spot(a, r)
        f = turned(d, UP if r < 2.6 else F)
        s = np.cross(d, f)
        k = (82, 70, 64, 74)[i % 4]
        bubble(w, d * (R + k * 0.92), d, turned(d, f + s * 0.8 * (-1) ** i), k, 58, 0.55, C, 3)
        dish(w, d * (R + k * 1.05), d, W.unit(turned(d, f + s * 0.8 * (-1) ** i) + d * 0.2), k * 0.56)
    links = []
    for i in range(5):
        links.append((None, i))
        links.append((i, 5 + (round((PLACES[i][0]) / (math.tau / 6))) % 6))
    for i in range(4):
        links.append((11 + i, 5 + round(PLACES[11 + i][0] / (math.tau / 6)) % 6))
        links.append((11 + i, 15))
    for x, y in links:                                            # so that you need not put your coat on
        p = UP if x is None else spot(*PLACES[x])
        q = spot(*PLACES[y])
        ang = math.acos(max(-1.0, min(1.0, p @ q)))
        n = max(2, int(ang * R / 46))
        for j in range(n):
            g = (j + 0.5) / n
            if g * ang * R < (150 if x is None else 78) or (1 - g) * ang * R < 78:
                continue
            d = W.unit(p * math.sin((1 - g) * ang) + q * math.sin(g * ang))
            e = W.unit(p * math.sin((0.99 - g) * ang) + q * math.sin((g + 0.01) * ang))
            f = turned(d, e - d)
            s = np.cross(d, f)
            w.part = "tunnel"
            for b in (-1.05, 0.0, 1.05):
                v = d * math.cos(b) + s * math.sin(b)
                w.plate(d * (R + 7) + v * 27, v, f, (27, 8, 43), B if j % 2 else W.BLUE)


def moon(w):
    # and once it was only that
    c = W.unit(F * 0.75 - S * 0.62 + UP * 0.42) * 880
    n = 90
    w.part = "moon"
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = 2.399963 * i
        v = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        w.plate(c + v * 122, v, turned(v, UP if abs(z) < 0.9 else F), (41, 13, 41), C)
    for m in range(3):                                            # or geese
        lead = spot(1.3 + 2.1 * m, 0.95 + 0.3 * m) * (R + 330)
        d = W.unit(lead)
        f = turned(d, UP + F * 0.4 * (m - 1))
        s = np.cross(d, f)
        for j in range(9):
            g = (j + 1) // 2 * (1 if j % 2 else -1)
            p = lead - f * abs(g) * 40 + s * g * 34
            w.part = "goose"
            w.plate(p, d, f, (13, 11, 40), B)
            w.plate(p + f * 31 + d * 2, d, f, (7, 7, 22), B)
            for q in (-1, 1):
                w.plate(p + s * q * 24 + d * 6 * (-1) ** j, W.unit(d - s * q * 0.4 * (-1) ** j), s, (17, 6, 36), W.BLUE)
    for i in range(26):                                           # everybody got out of bed
        a = 2.399963 * i
        d = spot(a, 0.62 + 1.9 * ((i * 0.618) % 1.0))
        if min(math.acos(max(-1.0, min(1.0, d @ spot(*q)))) for q in PLACES) * R < 108:
            continue
        person(w, d * (rise(d) + 4), d, turned(d, c - d * R), (A, B, C)[i % 3], (C, A, B)[i % 3], (2.4, 0.4) if i % 2 else (0.4, 0.4), 0.8)


def snow(w):
    def paint(d, i, h):
        k = math.sin(9 * d @ F + 4 * math.sin(3 * d @ S + d @ UP))
        return ("snow", B if k > 0.80 else W.BLUE, (i + 2 * h) % 3 == 0 and d @ UP < 0.6, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    biggest(w)
    others(w)
    moon(w)
    snow(w)
    core(w)
    air.fill(w, "snowman", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="flake")
    land.first(w, "man", "table", "horn", "dish", "stand", "dome", "goose", "moon", "tunnel", "snow", "core")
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
    "whole": look(F * 520 + S * 640 + UP * 760, UP * 500, 104, UP),
    "inside": look(UP * (R + 176) - W.unit(F + S * 0.5) * 100 + S * 60, UP * (R + 200) + W.unit(F + S * 0.5) * 300, 104, UP),
    "door": look(UP * (R + 200) + W.unit(F + S * 0.5) * 400, UP * (R + 130), 104, UP),
    "tunnels": look(spot(1.0, 0.62) * (R + 190), spot(1.62, 0.95) * (R + 40), 104, spot(1.2, 0.8)),
    "moon": look(-F * 500 + S * 440 + UP * 720, F * 600 - S * 440 + UP * 420, 104, UP),
    "far": look(-F * 820 - S * 480 + UP * 480, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Moon", "membrane": "Sleddogs", "cytoplasm": ("Downhill", "even"), "sky": "Listeners"}
FLORA = [
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zeus", "Charge", 4), ("Elasmotherium", "Time", 2), ("Megaloceros", "Mass", 2), ("SeaAngel", "Space", 4), ("Siskin", "Time", 4))]
HIVES = []
