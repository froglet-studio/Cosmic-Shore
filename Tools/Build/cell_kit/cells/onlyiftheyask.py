"""Thousands of tiny islands with one house and one tree on each, and little bridges joining some of them up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlyiftheyask"
SEED = 3925
NAME = "It Is Only an Island If It Has a Tree"
DESCRIPTION = "There are one thousand eight hundred and sixty-four. There was an argument about it. It has to stay up out of the water all the year round, and it has to have a tree on it, or else it is a rock and it does not count, and there is a man who goes round to look. That one has a tree and a house and nothing else, and if you want to go for a walk you have to do it round the kitchen. That one is a whole castle, that somebody began for his wife. Those two are in different countries, and there is a bridge between them the length of a bed, so that you can go abroad to put the bins out. In the winter it all freezes, and then it is only one place, and everybody goes and looks in at everybody else's window. There is one that is for sale. The tree is not looking well."
ORIGIN = {
    "maker": "a glacier that was in a hurry",
    "today": "a country made of front gardens",
    "needs": "a man who goes round to look at the trees",
}
G0 = 456.0
H = W.frame([0.14, 0.96, 0.23], [0.96, -0.18, 0.17])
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


SEA = 470.0
ISLES = []
for i, v in enumerate(W.fibonacci(30)):
    d = W.unit(X * v[0] + Y * v[1] + Z * v[2] + 0.05 * W.unit(np.array([math.sin(3.1 * i), math.sin(4.3 * i + 1), math.sin(5.7 * i + 2)])))
    ISLES.append((d, 66.0 + 22 * ((i * 0.381966) % 1) + (44 if i in (9, 5, 20) else 0)))


def block4(w, c, u, f, size, team, n=1):
    """Walls only, a floor at a time."""
    s = np.cross(u, f)
    a, h, b = size
    for k in range(n):
        y = h * (k + 0.5) / n
        for z in (-1, 1):
            w.plate(c + s * z * a / 2 + u * y, s, f, (h / n * 0.95, 8, b - 8), team if k % 2 == 0 else W.BLUE)
            w.plate(c + f * z * b / 2 + u * y, f, s, (h / n * 0.95, 8, a - 8), team if k % 2 == 0 else W.BLUE)


def tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (9 * K, 9 * K, 40 * K), W.BLUE)
    for h, r, t in ((46, 25, -0.2), (70, 21, 0.4), (92, 11, 1.0)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 70)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (25 * K, 6 * K, math.tau * r / 6 * K * 0.95), hue)


def house(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    block4(w, c, u, f, (40 * K, 40 * K, 54 * K), hue)
    w.part = "window"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 24 * K, s, f, (15 * K, 5, 22 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 13 * K + u * 54 * K, W.unit(s * z + u), f, (38 * K, 6 * K, 62 * K), roof)


def isles(w):
    for i, (u, R) in enumerate(ISLES):
        x, y = W.tangent_pair(u)
        big = R > 90
        n = 7 if not big else 13
        for h in range(2):
            for j in range(n):                                    # rock, going down into the water
                a = math.tau * (j + 0.5 * h) / n
                r = R * (1.0 - 0.14 * h) * (1 + 0.10 * math.sin(3 * a + i))
                e = x * math.cos(a) + y * math.sin(a)
                w.part = "rock"
                w.plate(u * (SEA + 10 + 38 * h) + e * r, W.unit(e + u * 0.35), np.cross(u, e), (41, 11, math.tau * r / n * 0.95), B)
        w.part = "lawn"
        for r, m in ((R * 0.24, 4), (R * 0.62, n)):
            for j in range(m):
                a = math.tau * j / m
                e = x * math.cos(a) + y * math.sin(a)
                w.plate(u * (SEA + 66) + e * r, u, np.cross(u, e), (R * 0.37, 9, math.tau * r / m * 0.94), A)
        g = SEA + 72
        a = 2.1 * i
        f = x * math.cos(a) + y * math.sin(a)
        s = np.cross(u, f)
        if i == 9:                                                # he began it for his wife
            w.part = "house"
            block4(w, u * g, u, f, (86, 116, 86), C, 3)
            for p in (-1, 1):
                for q in (-1, 1):
                    c = u * g + f * p * 50 + s * q * 50
                    H = 168 if p == q else 138
                    for h in range(4):
                        for j in range(6):
                            b = math.tau * j / 6
                            e = f * math.cos(b) + s * math.sin(b)
                            w.part = "house"
                            w.plate(c + e * 19 + u * H * (h + 0.5) / 4, e, u, (19, 7, H / 4 * 0.95), W.BLUE if h % 2 else C)
                    for j in range(6):
                        b = math.tau * j / 6
                        e = f * math.cos(b) + s * math.sin(b)
                        w.part = "roof"
                        w.plate(c + e * 12 + u * (H + 21), W.unit(e + u * 0.45), W.unit(u - e * 0.45), (20, 6, 46), B)
            tree(w, u * g + f * 98, u, 0.9, A)
        elif i % 9 == 4 and not big:                              # this does not count, but somebody has been
            w.part = "people"
            person(w, u * g, u, f, C, B, (2.7, 0.3), 0.8)
        else:
            tree(w, u * g - f * R * 0.45, u, 1.35 + 0.5 * ((i * 0.618) % 1), (A, B, A)[i % 3])
            house(w, u * g + f * R * 0.26, u, s, 1.3 if not big else 1.6, C, (B, C, B)[i % 3])
            if big:
                tree(w, u * g - f * R * 0.2 + s * R * 0.55, u, 1.25, A)
                house(w, u * g - s * R * 0.5, u, f, 0.9, C, B)
        if i % 2:
            w.sow(u * (g + 4) + s * R * 0.55, u, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])


def bridges(w):
    """So that you can go abroad to put the bins out."""
    done = 0
    for i, (u, R) in enumerate(ISLES):
        near = sorted((-(u @ v), j) for j, (v, r) in enumerate(ISLES) if j != i)[:2]
        for g, j in near:
            v, r = ISLES[j]
            if j < i or (i * 7 + j) % 7 == 0:
                continue
            t = W.unit(v - u)
            a, b = u * (SEA + 74) + t * R * 0.95, v * (SEA + 74) - t * r * 0.95
            L = np.linalg.norm(b - a)
            n = max(3, round(L / 30))
            done += 1
            for k in range(n):
                q0, q1 = k / n, (k + 1) / n
                P = lambda q: a + (b - a) * q + W.unit(a + b) * (0.16 * L * math.sin(math.pi * q) + 10)
                p, z = P(q0), P(q1)
                f = W.unit(z - p)
                o = W.unit(a + b)
                s = W.unit(np.cross(o, f))
                w.part = "bridge"
                w.plate((p + z) / 2, np.cross(f, s) * (1 if np.cross(f, s) @ o > 0 else -1), f, (25, 7, np.linalg.norm(z - p) * 0.95), (C, A)[done % 2])
                for y in (-1, 1):
                    w.plate((p + z) / 2 + s * y * 15 + o * 15, s, f, (6, 5, np.linalg.norm(z - p) * 0.97), W.BLUE)


def boats(w):
    for i in range(16):
        d = dirn(2.39996 * i + 0.9, math.asin(1 - 2 * (i + 0.5) / 16))
        if any(d @ u > math.cos((R + 44) / SEA) for u, R in ISLES):
            continue
        x, y = W.tangent_pair(d)
        f = x * math.cos(2 * i) + y * math.sin(2 * i)
        s = np.cross(d, f)
        c = d * (SEA + 8)
        w.part = "boat"
        for z in (-1, 1):
            w.plate(c + s * z * 11 + d * 8, W.unit(s * z - d * 0.4), f, (18, 5, 54), C)
        w.plate(c + d * 56, s, d, (5, 5, 86), W.BLUE)
        w.part = "sail"
        for h in range(3):
            w.plate(c + d * (36 + 24 * h) - f * (17 - 5 * h), W.unit(s + f * 0.15), d, (32 - 10 * h, 4, 23), (A, C, B)[i % 3])


def rise(d):
    return SEA + 3 * math.sin(12 * (d @ X) + 4 * (d @ Z)) + 2 * math.sin(17 * (d @ Y))


def sea(w):
    ground(w, rise, 28, lambda d, i, h: ("sea", W.BLUE if rise(d) < SEA + 2.6 else A, False, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    isles(w)
    bridges(w)
    boats(w)
    sea(w)
    core(w)
    air.fill(w, "tree", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="islet")
    land.first(w, "people", "window", "sail", "boat", "bridge", "leaf", "trunk", "roof", "house", "lawn", "rock", "sea", "core")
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
    "whole": look(eye(0.5, 900, 330), Y * 0, 106, Y),
    "castle": look(ISLES[9][0] * 800 + W.tangent_pair(ISLES[9][0])[0] * 330, ISLES[9][0] * 580, 96, ISLES[9][0]),
    "bridge": look(W.unit(ISLES[5][0] + W.tangent_pair(ISLES[5][0])[0] * 0.5) * 610, ISLES[5][0] * 540, 100, ISLES[5][0]),
    "low": look(W.unit(ISLES[20][0] + W.tangent_pair(ISLES[20][0])[1] * 0.32) * 540, ISLES[20][0] * 535, 104, ISLES[20][0]),
    "over": look(ISLES[26][0] * 900 - W.tangent_pair(ISLES[26][0])[1] * 200, ISLES[26][0] * 480, 104, W.tangent_pair(ISLES[26][0])[1]),
    "far": look(eye(3.6, 880, -420), Y * 0, 106, Y),
}
PARTS = {"nucleus": "Village", "membrane": "Tieddown", "cytoplasm": ("Mailroom", "streams"), "sky": "Stillwater"}
FLORA = [
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Charge", 4), ("Micromys", "Space", 4), ("Goose", "Time", 4), ("Waterscorpion", "Mass", 4), ("Manatee", "Mass", 2))]
HIVES = []
