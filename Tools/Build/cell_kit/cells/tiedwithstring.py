"""Nine floors of poles round a new building, and every joint is tied with string.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "tiedwithstring"
SEED = 3970
NAME = "It Is Only a Kind of Grass"
DESCRIPTION = "A tall building inside a cage of bamboo poles tied with string, with men walking about on it and no ropes."
ORIGIN = {
    "maker": "grass, really, and a great deal of string",
    "today": "forty floors up, on a plant",
    "needs": "the other end of this pole",
}
G0 = 456.0
H = W.frame([0.95, 0.28, 0.14], [-0.29, 0.95, 0.11])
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


FLOORS = 9
STEP = 66.0
WIDE = 118.0


def rise(d):
    return 466 + 2 * math.sin(6 * (d @ X) + 3 * (d @ Y))


def level(k):
    return 478 + STEP * k


def block(w):
    """There is a building in there. That is the easy part."""
    for k in range(FLOORS):
        for f, g in ((X, Y), (Y, -X), (-X, -Y), (-Y, X)):
            for j in range(4):
                c = Z * (level(k) + 30) + f * WIDE + g * (-88.5 + 59 * j)
                if k == FLOORS - 1 and (j + (f @ X)) % 2:
                    continue
                w.part = "window" if (j + k) % 2 else "wall"
                w.plate(c, f, Z, (55, 11, 57), A if (j + k) % 2 else W.BLUE)
    for i in range(4):
        for j in range(4):
            w.part = "roof"
            w.plate(Z * (level(FLOORS - 1) - 2) + X * (-81 + 54 * i) + Y * (-81 + 54 * j), Z, X, (52, 9, 52), W.BLUE)


def cage(w):
    """Every joint is a bit of string, tied by somebody who learned it from an uncle."""
    R = WIDE + 58
    for f, g in ((X, Y), (Y, -X), (-X, -Y), (-Y, X)):
        for j in range(6):
            p = f * (R + 5 * math.sin(3 * j)) + g * (-R + 2 * R * j / 5.4)
            H = level(FLOORS) + 22 + 40 * math.sin(2.7 * j + 3 * (f @ X))
            n = 12
            z0 = math.sqrt(max(0, 462 ** 2 - (p @ p)))
            for i in range(n):
                t = (i + 0.5) / n
                w.part = "pole"
                w.plate(p + Z * (z0 + (H - z0) * t) + g * 4 * math.sin(5 * t + j), f, Z, (10, 10, (H - z0) / n * 0.93), C)
        for k in range(FLOORS):
            z = level(k) + 6 + 7 * math.sin(2 * k + (f @ Y))
            for i in range(6):
                w.part = "rail"
                w.plate(Z * z + f * (R + 14) + g * (-R + 2 * R * (i + 0.5) / 6 + 10 * math.sin(k)), f, W.unit(g + Z * 0.04 * math.sin(3 * k)), (9, 9, 2 * R / 6 * 0.96), C if i % 2 else B)
            if k % 2 == 0:
                for i in range(6):
                    w.part = "board"
                    w.plate(Z * (z + 11) + f * (R - 22) + g * (-R + 2 * R * (i + 0.5) / 6), Z, g, (34, 6, 2 * R / 6 * 0.92), B if i % 2 else W.BLUE)
        for k in range(0, FLOORS - 1, 2):                         # and one across, so that it does not lie down
            for s in (-1, 1):
                a = Z * level(k) + f * (R + 27) + g * s * R * 0.9
                b = Z * level(k + 2) + f * (R + 27) - g * s * R * 0.05
                w.part = "cross"
                bar(w, a, b, 4, 8, C)
        for j in range(6):
            for k in range(FLOORS):
                w.part = "string"
                w.plate(Z * (level(k) + 6) + f * (R + 23) + g * (-R + 2 * R * j / 5.4), f, W.unit(g + Z), (7, 5, 23), A)


def net(w):
    """The green stuff is to catch the pencils."""
    R = WIDE + 98
    for k in range(FLOORS - 2):
        for j in range(7):
            sag = 15 * math.sin(math.pi * (j + 0.5) / 7) + 9 * math.sin(k + 2 * j)
            if (j * 3 + k * 5) % 11 == 0:
                continue
            w.part = "net"
            w.plate(Z * (level(k) + 38) + Y * (R + sag) + X * (-R + 2 * R * (j + 0.5) / 7), W.unit(Y + X * 0.25 * math.cos(math.pi * (j + 0.5) / 7)), Z, (2 * R / 7 * 0.93, 5, STEP * 0.93), B if (j + k) % 3 else A)


def men(w):
    """No, no ropes. Why, are you going to fall?"""
    R = WIDE + 58
    for k in range(17):
        f, g = ((X, Y), (-Y, X), (-X, -Y))[k % 3]
        m = (k * 4 + 1) % FLOORS
        m -= m % 2
        q = -0.76 + 1.52 * ((k * 0.618) % 1)
        c = Z * (level(m) + 25) + f * (R - 22) + g * R * q
        w.part = "people"
        face = f if k % 4 else g
        person(w, c, Z, face, (A, B, A)[k % 3], C if k % 3 else A, ((2.6, 1.2), (1.4, 1.4), (0.4, 2.9), (1.9, 1.9))[k % 4], 0.46)
    for k in range(3):                                            # this one is handing it up to this one
        c = Z * (level(FLOORS - 1) + 70 + 0 * k) + X * (-90 + 88 * k) - Y * 40
        w.part = "people"
        person(w, Z * (level(FLOORS - 1) + 8) + X * (-90 + 88 * k) - Y * 40, Z, Y if k != 1 else -Y, (B, A, C)[k], C if k != 2 else A, (2.7, 2.7), 0.62)
    w.part = "carried"
    bar(w, Z * (level(FLOORS - 1) + 92) - X * 330 - Y * 40, Z * (level(FLOORS - 1) + 100) + X * 330 - Y * 40, 12, 13, C, B)


def lorry(w):
    """Here come some more, and they are longer than the lorry."""
    for m in range(2):
        d = (W.unit(X * 0.82 - Y * 0.55 - Z * 0.05), W.unit(-X * 0.7 - Y * 0.68 - Z * 0.16))[m]
        f = turned(d, np.cross(Z, d) * (1 if m else -1))
        g = np.cross(d, f)
        c = d * (rise(d) + 4)
        for i in range(3):
            for s in (-1, 1):
                w.part = "wheel"
                w.plate(c + f * (-62 + 58 * i) + g * s * 34 + d * 15, g, f, (30, 13, 30), W.BLUE)
        w.part = "lorry"
        w.plate(c + d * 37 - f * 20, d, f, (72, 11, 142), B)
        w.plate(c + d * 66 + f * 74, f, d, (72, 44, 72), A if m else C)
        w.plate(c + d * 80 + f * 99, f, d, (58, 6, 28), W.BLUE)
        for i in range(9):
            w.part = "bundle"
            a = c + d * (54 + 17 * (i // 3)) + g * (-19 + 19 * (i % 3)) - f * 210
            for j in range(4):
                p = a + f * (42 + 71 * j)
                if (p - c) @ f > 44:
                    continue
                w.plate(p - d * 10 * max(0, 1 - j) ** 2, d, f, (15, 13, 67), C if (i + j) % 2 else B)
    for i in range(3):
        w.part = "flag"
    d = W.unit(X * 0.82 - Y * 0.55 - Z * 0.05)


def bamboo(w):
    """And round the back it is growing. It has gone up nine inches since you came in."""
    for i, d in enumerate(W.fibonacci(420)):
        if d @ Z > -0.30:
            if d @ Z < 0.40 and i % 9 == 0 and max(d @ W.unit(X * 0.82 - Y * 0.55), d @ W.unit(-X * 0.7 - Y * 0.68)) < 0.85:
                w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i // 9 % 3])
            continue
        if math.sin(7 * (d @ X)) * math.sin(7 * (d @ Y) + 1) > 0.35:
            continue
        x, y = W.tangent_pair(d)
        n = 5 + (i * 7) % 4
        v = d
        p = d * (rise(d) - 2)
        for j in range(n):
            v = W.unit(v + x * 0.03 * math.sin(i) * j / 3)
            w.part = "stem"
            w.plate(p + v * 24, W.unit(x - v * (x @ v)), v, (10, 10, 43), C if j % 2 else B)
            if j > 1:
                o = x * math.cos(2.4 * j + i) + y * math.sin(2.4 * j + i)
                w.part = "leaf"
                for s in (0, 1):
                    e = o if s == 0 else -o
                    w.plate(p + v * 46 + e * 23, W.unit(v + e * 0.4), W.unit(e - v * 0.4), (10, 4, 36), A)
            p = p + v * 47


def floor(w):
    def paint(d, i, h):
        if d @ Z < -0.28:
            return ("soil", B if (i + h) % 2 else W.BLUE, False, 0)
        return ("street", W.BLUE if (i // 2 + h) % 3 else A, False, 0)
    ground(w, rise, 28, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    men(w)
    block(w)
    cage(w)
    net(w)
    lorry(w)
    bamboo(w)
    floor(w)
    core(w)
    air.fill(w, "parcel", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "carried", "string", "cross", "rail", "board", "pole", "net", "window", "wall", "roof", "bundle", "lorry", "wheel", "stem", "leaf", "street", "soil", "core")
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
    "whole": look(X * 760 + Z * 860 - Y * 430, Z * 700, 106, Z),
    "up": look(Z * 520 + X * 300 - Y * 250, Z * 900 + X * 60, 108, Z),
    "boards": look(Z * (level(4) + 60) + X * (WIDE + 40) - Y * 330, Z * (level(4) + 50) + X * (WIDE + 40) + Y * 60, 106, Z),
    "top": look(Z * 1140 + X * 210 - Y * 200, Z * 980, 106, Z),
    "grove": look(-Z * 700 + X * 300, -Z * 560 - Y * 160, 108, -Z),
    "far": look(-X * 860 + Y * 480 + Z * 360, Z * 300, 108, Z),
}
PARTS = {"nucleus": "Village", "membrane": "Kaijuday", "cytoplasm": ("Goingup", "even"), "sky": "Recitals"}
FLORA = [
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("LeafInsect", "Time", 4), ("Spirobranchus", "Space", 4), ("Ichneumon", "Mass", 4), ("Panorpa", "Charge", 4), ("StagBeetle", "Mass", 4))]
HIVES = []
