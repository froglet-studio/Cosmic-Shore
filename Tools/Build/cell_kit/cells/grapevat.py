"""A very large wooden tub of grapes with nine people in it with their trousers rolled up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "grapevat"
SEED = 3997
NAME = "Has Everybody Washed Their Feet"
DESCRIPTION = "They have picked all of it, and it is in the big tub, and nine people are walking about on it and singing. It runs out of a hole at the bottom. You will have had some."
ORIGIN = {
    "maker": "grapes, and nine pairs of feet",
    "today": "something for the table",
    "needs": "everybody to have washed them",
}
G0 = 456.0
H = W.frame([0.96, -0.20, 0.19], [0.21, 0.98, -0.02])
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


def rise(d):
    return 467 + 11 * math.sin(4 * (d @ X) + 1) * math.sin(4 * (d @ Y)) * (1 - max(0.0, d @ Z)) + 26 * (max(0.0, -(d @ Z)) ** 2)


V, FLOOR = 262, 520


def ring(a):
    return X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)


def grape(w, c, u, r, hue):
    x, y = W.tangent_pair(u)
    for i in range(4):
        o = x * math.cos(math.tau * i / 4) + y * math.sin(math.tau * i / 4)
        w.plate(c + o * r * 0.62, W.unit(o + u * 0.15), u, (r * 1.05, r * 0.5, r * 1.15), hue)
    w.plate(c + u * r * 0.72, u, x, (r * 0.95, r * 0.45, r * 0.95), hue)


def vat(w):
    n = 44
    for i in range(n):
        o, s = ring(math.tau * i / n)
        for h in range(3):
            w.part = "stave"
            w.plate(Z * (FLOOR - 28 + 62 * h) + o * (V + 9 * h), W.unit(o - Z * 0.14), Z, (math.tau * V / n * 0.93, 15, 59), C if h != 1 else W.BLUE)
        for h in range(2):
            w.part = "hoop"
            w.plate(Z * (FLOOR + 2 + 62 * h) + o * (V + 21 + 9 * h), o, s, (17, 7, math.tau * (V + 26) / n * 0.96), A)
        if i % 4 == 0:
            d = W.unit(Z * 440 + o * V)
            w.part = "leg"
            w.plate(d * 492, o, Z, (25, 25, 64), A)
    for k in range(3):
        R = (58, 136, 214)[k]
        for i in range((5, 11, 17)[k]):
            o, s = ring(math.tau * i / (5, 11, 17)[k])
            w.part = "floor"
            w.plate(Z * (FLOOR - 44) + o * R, Z, o, (math.tau * R / (5, 11, 17)[k] * 0.92, 11, 72), W.BLUE)


def grapes(w):
    """They were up a hill this morning, minding their own business."""
    for i in range(125):
        r = 238 * math.sqrt((i + 0.5) / 125)
        o, s = ring(2.39996 * i)
        if any(abs(math.hypot(r * math.cos(2.39996 * i) - 158 * math.cos(math.tau * k / 9), r * math.sin(2.39996 * i) - 158 * math.sin(math.tau * k / 9))) < 26 for k in range(9)):
            continue
        w.part = "grape"
        grape(w, Z * (FLOOR + 4 + 7 * math.sin(2.1 * i)) + o * r, W.unit(Z + o * 0.2 * math.sin(i)), 19, B if i % 6 else A)


def feet(w):
    """It is a song about a man who had a boat. It has got forty verses, and the boat goes down in the second."""
    for k in range(9):
        o, s = ring(math.tau * k / 9)
        c = Z * (FLOOR + 10 + (24 if k % 2 else 0)) + o * 158
        w.part = "people"
        person(w, c, W.unit(Z + s * 0.12 * (-1) ** k), -o if k % 3 else s, (C, W.BLUE, A)[k % 3], (A, C, W.BLUE)[k % 3], ((2.6, 2.6), (2.9, 1.2), (1.6, 2.8))[k % 3], 1.45)
        for j in range(4):
            e = o * math.cos(1.6 * j + k) + s * math.sin(1.6 * j + k)
            w.part = "splash"
            w.plate(c + e * (39 + 6 * j) + Z * (22 + 13 * j), W.unit(np.cross(Z, e)), W.unit(Z + e * 0.7), (8, 6, 21), B)


def spout(w):
    """You will have had some."""
    o, s = ring(-0.5)
    a = Z * (FLOOR - 34) + o * (V + 12)
    for i in range(3):
        w.part = "pipe"
        for z in (-1, 1):
            w.plate(a + o * (17 + 30 * i) - Z * 6 * i + s * z * 16, s, W.unit(o - Z * 0.2), (22, 7, 29), A)
        w.plate(a + o * (17 + 30 * i) - Z * (6 * i + 13), Z, W.unit(o - Z * 0.2), (28, 7, 29), A)
    e = a + o * 104 - Z * 18
    p = W.unit(e + o * 34)
    base = p * (rise(p) + 6)
    for i in range(7):
        t = (i + 0.5) / 7
        q = e + (base - e) * t + o * 24 * math.sin(math.pi * t)
        w.part = "juice"
        w.plate(q, s, W.unit(base - e + o * 60 * math.cos(math.pi * t)), (23, 15, 27), B)
    x, y = W.tangent_pair(p)
    for i in range(12):
        g = x * math.cos(math.tau * i / 12) + y * math.sin(math.tau * i / 12)
        w.part = "tub"
        w.plate(base + g * 58 + p * 17, W.unit(g + p * 0.1), p, (28, 9, 42), C)
        if i % 2:
            w.part = "juice"
            w.plate(base + g * 32 + p * 17, p, g, (27, 8, 38), B)
    for i in range(3):
        d = W.unit(p + (o * 0.10 * (i - 1) + s * 0.24) if i != 1 else p - s * 0.24)
        w.part = "people"
        person(w, d * (rise(d) + 4), d, turned(d, p - d), (W.BLUE, C, A)[i], B, (1.4, 0.4), 1.1)
        w.part = "bucket"
        w.plate(d * (rise(d) + 44) + turned(d, p - d) * 40, turned(d, p - d), d, (24, 20, 28), A if i != 2 else C)


def barrels(w):
    for q in (1.0, 2.5, 4.2):
        d = W.unit(Z * 0.52 + X * math.cos(q) * 0.85 + Y * math.sin(q) * 0.85)
        f = turned(d, np.cross(Z, d))
        g = np.cross(d, f)
        c = d * (rise(d) + 3)
        for r, n in enumerate((3, 2, 1)):
            for j in range(n):
                m = c + g * (j - (n - 1) / 2) * 76 + d * (36 + 64 * r)
                for i in range(9):
                    a = math.tau * i / 9
                    o = g * math.cos(a) + d * math.sin(a)
                    for z in (-1, 1):
                        w.part = "barrel"
                        w.plate(m + o * 31 + f * z * 25, W.unit(o + f * z * 0.16), f, (21, 8, 46), C if (r + j) % 2 else A)
                w.part = "lid"
                for z in (-1, 1):
                    w.plate(m + f * z * 45, f, d, (42, 6, 42), W.BLUE)


def vines(w):
    """And that is where they come from, and it all wants doing again next year."""
    for h, lat in enumerate((0.30, 0.02, -0.26, -0.54, -0.82, -1.10)):
        n = max(6, round(46 * math.cos(lat)))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o, s = ring(a)
            d = W.unit(o * math.cos(lat) + Z * math.sin(lat))
            if d @ W.unit(Z * 0.52 + ring(-0.5)[0] * 0.7) > 0.93 or any(d @ W.unit(Z * 0.52 + X * math.cos(q) * 0.85 + Y * math.sin(q) * 0.85) > 0.93 for q in (1.0, 2.5, 4.2)):
                continue
            if i % 7 == 6:
                w.sow(d * (rise(d) + 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + h) % 3])
                continue
            c = d * (rise(d) + 2)
            f = turned(d, s)
            g = np.cross(d, f)
            w.part = "post"
            w.plate(c + d * 38, f, d, (9, 9, 76), W.BLUE)
            for j in range(4):
                w.part = "leaf"
                w.plate(c + d * (62 + 17 * (j % 2)) + f * (-27 + 18 * j) + g * (10 if j % 2 else -10), W.unit(g * (1 if j % 2 else -1) + d * 0.5 + f * 0.4 * math.sin(3 * j + i)), f, (29, 6, 31), A)
            if (i + h) % 2:
                for j in range(3):
                    w.part = "bunch"
                    w.plate(c + d * (43 - 12 * j) + f * 27, g, f, (13, 22 - 6 * j, 24 - 7 * j), B)


def ground_(w):
    def paint(d, i, h):
        return ("earth", (B if i % 2 else C) if h % 3 == 0 else (W.BLUE if h % 3 == 1 else (A if i % 3 == 0 else W.BLUE)), False, 0)
    ground(w, rise, 30, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    feet(w)
    spout(w)
    vat(w)
    grapes(w)
    barrels(w)
    vines(w)
    ground_(w)
    core(w)
    air.fill(w, "barrel", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boot")
    land.first(w, "people", "splash", "bucket", "juice", "pipe", "tub", "hoop", "stave", "leg", "grape", "floor", "lid", "barrel", "bunch", "leaf", "post", "earth", "core")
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
    "whole": look(Z * 860 + X * 700 - Y * 460, Z * 430, 104, Z),
    "in": look(Z * 720 + X * 330 + Y * 60, Z * 540 - X * 60, 104, Z),
    "down": look(Z * 1050 + Y * 130, Z * 500, 100, X),
    "spout": look(ring(-0.5)[0] * 680 + ring(-0.5)[1] * 190 + Z * 520, ring(-0.5)[0] * 330 + Z * 440, 102, Z),
    "rows": look(ring(3.4)[0] * 560 - Z * 60, ring(4.0)[0] * 500 - Z * 70, 106, ring(3.7)[0]),
    "far": look(-X * 900 + Y * 520 - Z * 260, Z * 80, 108, Z),
}
PARTS = {"nucleus": "Feast", "membrane": "Grapes", "cytoplasm": ("Cordial", "clumps"), "sky": "Hadathought"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Peafowl", "Charge", 4), ("Pteridophora", "Mass", 4), ("Quetzal", "Time", 4), ("Macaw", "Time", 3), ("Aphrodita", "Space", 4))]
HIVES = []
