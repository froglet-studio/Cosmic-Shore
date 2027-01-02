"""Hundreds of tall thin islands standing straight up out of flat green water, and brown sails going between them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thedragoncamedown"
SEED = 4201
NAME = "He Came Down Here for a Drink"
DESCRIPTION = "There was a dragon who lived up in the hills, and he came down to the sea one day in a great hurry, and wherever his tail hit the ground it made a valley, and when he jumped in the water came up and filled them all. So these are the bits in between. There are nineteen hundred and sixty nine, and they are as tall as a church and about as wide, with trees on the top like hair. Some of them have got a hole right through. There are boats going round and round between them with ribbed sails like a bat, and there is a school, and it floats, and a dog on a raft who barks at the postman. The dragon is still down there. When the water goes flat you can see some of him. Go in and out between them, through the one with a hole, and follow his back along the bottom."
ORIGIN = {
    "maker": "some hills, and somebody in a hurry",
    "today": "the sea, that came up and filled the holes in",
    "needs": "a drink",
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


HOLES = ((0.0, 0.0), (1.1, 1.0), (3.3, 0.95), (5.2, 1.15), (2.2, 2.1), (4.4, 2.3))


def back(t):
    """he is still down there. t is how far along him"""
    r = 0.62 + 0.42 * math.sin(3 * t + 0.4) + 0.75 * (t / math.tau)
    return spot(1.25 * t, r)


def depth(t):
    return R + 14 + 25 * math.sin(13 * t)


def dragon(w):
    n = 120
    for i in range(n):
        t = 0.25 + 5.9 * i / n
        c, q = back(t) * depth(t), back(t + 0.049) * depth(t + 0.049)
        v = W.unit(q - c)
        d = W.unit(c)
        o = W.unit(d - v * (d @ v))
        s = np.cross(o, v)
        k = min(1.0, 0.35 + 2.2 * i / n, 0.16 + 2.6 * (n - i) / n)
        if depth(t) < R - 4:
            continue
        w.part = "dragon"
        for j in range(5):
            g = -1.15 + 0.575 * j
            m = o * math.cos(g) + s * math.sin(g)
            w.plate(c + m * 29 * k, m, v, (17 * k, 8, np.linalg.norm(q - c) * 0.94), C if (i + j) % 3 else W.BLUE)
        if i % 2 == 0:
            w.part = "fin"
            w.plate(c + o * 47 * k, s, W.unit(o - v * 0.6), (22 * k, 6, 36 * k), C)
    t = 0.25 + 5.9 * 0.02
    c = back(t) * (depth(t) + 22)                                 # having a drink
    v = W.unit(back(t - 0.05) - back(t))
    d = W.unit(c)
    v = W.unit(v - d * (v @ d))
    s = np.cross(d, v)
    c = c + v * 34
    w.part = "head"
    for i, (r, y) in enumerate(((24, 12), (30, 20), (24, 16), (17, 6))):
        hoop(w, c + v * (8 + 29 * i) + d * y, v, d, r, 7, 27, 8, (C,), (0.1, 0.0, -0.3, -0.4)[i], 0.5 * (i % 2))
    for m in (-1, 1):
        w.plate(c + v * 48 + d * 46 + s * m * 17, W.unit(s * m + v), d, (17, 8, 17), A)
        for i in range(3):
            w.plate(c + d * (52 + 19 * i) + s * m * (17 + 6 * i) - v * 17 * i, s, W.unit(d - v * (0.4 + 0.3 * i)), (10 - 2 * i, 10 - 2 * i, 24), W.BLUE)
        for i in range(4):
            w.plate(c + v * (108 + 20 * i) + s * m * (19 + 13 * i) + d * (10 + 9 * math.sin(1.5 * i)), d, W.unit(v + s * m * 0.7), (6, 6, 23), W.BLUE)
        w.plate(c + v * 104 + d * 22 + s * m * 8, d, v, (8, 9, 9), B)


def island(w, d, k, n, hollow=False):
    f = turned(d, F if abs(d @ F) < 0.8 else S)
    s = np.cross(d, f)
    u = W.unit(d + 0.05 * f * math.sin(n) + 0.05 * s * math.cos(2 * n))
    c = d * (R - 10)
    rows = 4 + (n * 3) % 4
    for h in range(rows):
        r = (33, 46, 48, 45, 41, 36, 29, 23)[h] * k * (1 + 0.08 * math.sin(2.2 * h + n))
        m = max(6, round(math.tau * r / 40))
        w.part = "rock"
        hoop(w, c + u * (20 + 41 * h) * k, u, f, r, m, 39 * k, 12, (W.BLUE,) if (h + n) % 3 else (B,), (-0.35, 0.0, 0.0, 0.05, 0.08, 0.15, 0.2, 0.25)[h], 0.5 * (h % 2) + 0.1 * n)
    q = c + u * (20 + 41 * (rows - 0.45)) * k
    r = (33, 46, 48, 45, 41, 36, 29, 23)[rows - 1] * k
    w.part = "rock"
    w.plate(q, u, f, (r * 1.3, 12, r * 1.3), W.BLUE)
    trees(w, q, u, f, s, r, n)


def trees(w, q, u, f, s, r, n):
    """like hair"""
    for j in range(9):
        g = 2.4 * j + n
        x = (f * math.cos(g) + s * math.sin(g)) * r * 0.33 * math.sqrt(j)
        w.part = "tree"
        w.plate(q + x + u * (17 + 5 * (j % 3)), W.unit(f * math.cos(g) + s * math.sin(g) + u * 0.4), W.unit(u + x / 90), (24, 9, 29), A)


def arch(w, d, n):
    """right through"""
    f = turned(d, F if abs(d @ F) < 0.8 else S)
    f = W.unit(f * math.cos(1.1 * n) + np.cross(d, f) * math.sin(1.1 * n))
    s = np.cross(d, f)
    c = d * (R - 8)
    for h in range(7):
        for m in (-1, 1):
            r = 34 + 5 * math.sin(2 * h + m)
            x = 98 - (0, 0, 2, 8, 20, 38, 62)[h]
            w.part = "rock"
            hoop(w, c + d * (20 + 40 * h) + s * m * x, W.unit(d - s * m * (0, 0, 0.1, 0.25, 0.4, 0.6, 0.9)[h]), f, r, 7, 39, 12, (W.BLUE,) if (h + n) % 3 else (B,), 0.0, 0.5 * (h % 2))
    q = c + d * 318
    for i in range(3):
        w.plate(q + s * (i - 1) * 45 - d * 9 * abs(i - 1), W.unit(d + s * (i - 1) * 0.4), f, (44, 12, 74), W.BLUE)
        trees(w, q + s * (i - 1) * 45, d, f, s, 27, n + i)


def junk(w, d, f, n):
    """ribbed like a bat"""
    s = np.cross(d, f)
    c = d * (R + 6)
    for i in range(6):
        x = (i - 2.5) / 2.5
        h = math.sqrt(max(0.15, 1 - 0.8 * x * x))
        for m in (-1, 1):
            w.part = "hull"
            w.plate(c + f * x * 58 + s * m * 20 * h + d * (12 + 14 * x * x), W.unit(s * m - d * 0.4), f, (25, 7, 23), B)
        w.plate(c + f * x * 58 + d * (18 + 14 * x * x), d, f, (30 * h, 6, 22), W.BLUE)
    for z, (x, k) in enumerate(((22, 1.0), (-28, 0.78))):
        w.part = "hull"
        for h in range(4):
            w.plate(c + f * x + d * (36 + 40 * h * k), f, d, (7, 7, 38 * k), W.BLUE)
        a = W.unit(f * 0.75 + s * 0.65)
        b = np.cross(d, a)
        for j in range(5):
            g = 0.18 * (j - 1)
            v = W.unit(a * math.cos(g) + d * math.sin(g))
            w.part = "sail"
            for i in range(2):
                w.plate(c + f * x + b * 9 + d * (44 + 25 * j) * k - v * (4 - 41 * i) * k - a * 14 * k, b, v, (22 * k, 5, 39 * k), C if (i + j) % 4 else W.BLUE)
    person(w, c - f * 50 + d * 26, d, f, A, C, (0.6, 1.4), 0.5)


def bay(w):
    SEEN.clear()
    path = [back(0.25 + 5.9 * i / 60) for i in range(61)]
    for i, (a, r) in enumerate(HOLES):
        d = spot(a, r)
        SEEN.append((d, 0.36))
        arch(w, d, i)
    n = 0
    for k in range(3000):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if any(math.acos(max(-1.0, min(1.0, d @ q))) < max(t, 0.30) for q, t in SEEN) or any(d @ q > math.cos(0.17) for q in path):
            continue
        SEEN.append((d, 0.30))
        n += 1
        island(w, d, 0.85 + 0.42 * ((n * 0.618) % 1.0), n)
    n = 0
    for k in range(3000):                                         # boats, going round and round
        z = 1 - 2 * ((k * 0.7549 + 0.37) % 1.0)
        a = math.tau * ((k * 0.5698 + 0.21) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if any(math.acos(max(-1.0, min(1.0, d @ q))) < (0.215 if t < 0.35 else 0.34) for q, t in SEEN) or any(d @ q > math.cos(0.15) for q in path):
            continue
        SEEN.append((d, 0.42))
        n += 1
        if n == 3:                                                # there is a school, and it floats
            f = turned(d, F if abs(d @ F) < 0.8 else S)
            s = np.cross(d, f)
            c = d * (R + 8)
            w.part = "hull"
            for i in range(3):
                w.plate(c + f * (i - 1) * 38, d, s, (36, 9, 92), B)
                w.plate(c + f * (i - 1) * 38 + s * 32 + d * 30, s, f, (44, 7, 36), A)
                w.plate(c + f * (i - 1) * 38 - s * 20 + d * 30, s, f, (44, 7, 36), A)
                w.plate(c + f * (i - 1) * 38 + d * 60 + s * 6, d, s, (36, 8, 74), C)
            for i in range(4):
                person(w, c + f * (i - 1.5) * 27 - s * 40 + d * 5, d, -s, (A, C)[i % 2], B, ((0.4, 0.4), (0.4, 2.6))[i % 2], 0.4)
            continue
        junk(w, d, turned(d, F * math.cos(2 * n) + S * math.sin(2 * n) + UP * 0.3), n)


SEEN = []


def water(w):
    def paint(d, i, h):
        return ("water", A if (i // 2 + 2 * h) % 5 == 0 else W.BLUE, (i + 2 * h) % 5 == 0, 0)
    ground(w, lambda d: R - 8, 44, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    bay(w)
    dragon(w)
    water(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="gulls")
    land.first(w, "man", "head", "fin", "dragon", "sail", "hull", "tree", "rock", "water", "core")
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
    "whole": look(F * 640 + S * 640 + UP * 760, UP * 460, 104, UP),
    "arch": look(spot(1.1 + math.pi / 2, 0.42) * 560, UP * 600, 104, UP),
    "dragon": look(back(0.02) * 720, back(0.62) * 500, 104, UP),
    "boats": look(spot(2.2, 0.55) * 690, spot(2.6, 1.05) * 560, 104, UP),
    "along": look(back(1.9) * 700, back(2.45) * 500, 104, UP),
    "far": look(-F * 960 - S * 420 + UP * 420, UP * 180, 104, UP),
}
PARTS = {"nucleus": "Peaks", "membrane": "Treasuremap", "cytoplasm": ("Quayside", "even"), "sky": "Fjord"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Eunice", "Space", 4), ("Solaster", "Charge", 4), ("Chimaera", "Mass", 4), ("Euprymna", "Time", 4), ("Octopus", "Time", 4))]
HIVES = []
