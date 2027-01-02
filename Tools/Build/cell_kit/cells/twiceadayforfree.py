"""A mill that lets the sea in behind it, shuts the gate, and grinds while the tide goes out.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twiceadayforfree"
SEED = 3944
NAME = "The Moon Does Most of the Work"
DESCRIPTION = "A tide mill on a long dam with a pond behind it, sea gates standing open, a wheel under the house and flour sacks going up on a hoist."
ORIGIN = {
    "maker": "the moon, mostly",
    "today": "a door that the sea can open and cannot close",
    "needs": "some corn",
}
G0 = 456.0
H = W.frame([0.16, 0.96, 0.22], [0.95, -0.21, 0.22])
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


DAM = 0.30
N = 40


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)


def rise(d):
    a = float(d @ Z)
    if a > DAM + 0.03:
        return 520 + 2 * math.sin(9 * (d @ X)) * math.sin(8 * (d @ Y))
    return 468 + 5 * math.sin(11 * a + 2 * (d @ X))


def ring(t, z=DAM):
    """A place on the dam, outwards, along it, and towards the pond."""
    e = X * math.cos(t) + Y * math.sin(t)
    d = W.unit(e * math.sqrt(1 - z * z) + Z * z)
    f = -X * math.sin(t) + Y * math.cos(t)
    p = np.cross(d, f)
    return d, f, p if p @ Z > 0 else -p


def dam(w):
    """Stone, all the way round, with eight doors in it."""
    for i in range(N):
        d, f, p = ring(math.tau * i / N)
        L = math.tau * 500 * 0.954 / N
        gate = i % 5 == 2
        if i % N in (0, 1, N - 1):
            continue
        if gate:                                                  # two leaves, open towards the pond, because the sea is pushing
            for x in (-1, 1):
                h = W.unit(p * 0.88 - f * x * 0.48)
                w.part = "gate"
                w.plate(d * 512 + f * x * (L / 2 - 5) + h * 40, np.cross(h, d), d, (76, 9, 78), C)
                w.plate(d * 562 + f * x * (L / 2 - 5) + h * 62, d, h, (13, 11, 120), B)      # the arm you push it with
                w.part = "post"
                w.plate(d * 520 + f * x * (L / 2 + 9), f, d, (30, 16, 104), W.BLUE)
            for h in range(3):                                    # in it comes
                w.part = "rush"
                w.plate(d * (520 + 5 * h) + p * (54 + 50 * h), W.unit(d + p * 0.2), p, (50 + 16 * h, 8, 44), A)
            continue
        w.part = "stone"
        for h in range(3):
            w.plate(d * (483 + 31 * h) - p * (24 - 5 * h), W.unit(-p + d * 0.15), f, (30, 13, L * 0.95), B if (i + h) % 2 else W.BLUE)
        w.plate(d * 566, d, f, (62, 12, L * 0.95), W.BLUE if i % 2 else B)
        if i % 5 == 0:
            w.part = "people"
            person(w, d * 573, d, -p, (C, A)[i // 5 % 2], W.BLUE, (2.6, 1.0), 0.75)


def mill(w):
    """The house sits on the dam and the wheel sits under the house."""
    d, f, p = ring(0)
    c = d * 572
    for x in (-1, 1):                                             # four floors
        for h in range(4):
            w.part = "house"
            w.plate(c + f * x * 104 + d * (30 + 58 * h), f, d, (120, 11, 55), C if h % 2 else W.BLUE)
            for z in (-1, 0, 1):
                w.plate(c + p * x * 64 + f * z * 66 + d * (30 + 58 * h), p, d, (40, 11, 55), C if h % 2 == 0 else W.BLUE)
    for x in (-1, 1):
        for h in range(3):
            w.part = "roof"
            y = (h + 0.5) / 3
            w.plate(c + d * (238 + 78 * y) + p * x * 74 * (1 - y), W.unit(d * 0.70 + p * x), f, (32, 9, 226), B if h % 2 else A)
    for i, h in enumerate((0, 1, 2)):                             # flour, going up on a hoist
        w.part = "sack"
        w.plate(c - p * 104 + d * (40 + 76 * h), d, f, (27, 27, 38), A)
        w.part = "rope"
        w.plate(c - p * 104 + d * (80 + 76 * h), p, d, (5, 5, 32), W.BLUE)
    w.part = "house"
    w.plate(c - p * 92 + d * 282, d, p, (20, 14, 66), C)
    R = 92                                                        # and round it goes
    m = d * 556 - p * 150
    ax = f
    for j in range(20):
        a = math.tau * j / 20
        e = d * math.cos(a) + p * math.sin(a)
        t = np.cross(ax, e)
        for z in (-1, 1):
            w.part = "wheel"
            w.plate(m + e * R + ax * z * 42, e, t, (13, 12, math.tau * R / 20 * 0.95), C)
        w.part = "paddle"
        w.plate(m + e * (R + 2), t, ax, (36, 7, 70), A if j % 2 else W.BLUE)
        if j % 4 == 0:
            for z in (-1, 1):
                w.part = "wheel"
                w.plate(m + e * R / 2 + ax * z * 42, t, e, (12, 9, R * 0.80), B)
    w.part = "wheel"
    w.plate(m, d, ax, (18, 18, 130), B)
    for i in range(3):                                            # the miller, white all over, and the two who are waiting
        u, g, q = ring(0.24 + 0.05 * i)
        w.part = "people"
        person(w, u * 573, u, -g, (W.BLUE, C, A)[i], (A, B, B)[i], (0.6, 0.6) if i else (2.7, 0.5), 1.0)


def moon(w):
    """It is on a rope. That is how it does it."""
    e = W.unit(X * 0.62 - Z * 0.86 + Y * 0.12)
    c = e * 930
    x, y = W.tangent_pair(e)
    R = 122
    dents = [W.unit(-e + x * 0.6 * math.cos(2.4 * i) + y * 0.6 * math.sin(2.4 * i)) for i in range(5)]
    for i, n in enumerate(W.fibonacci(150)):
        hit = max(n @ q for q in dents) > 0.93
        w.part = "moon"
        w.plate(c + n * (R - (7 if hit else 0)), n, W.tangent_pair(n)[0], (31, 9, 31), A if hit else C)
    for k in range(3):                                            # three ropes, to the top of the sea
        o = x * math.cos(math.tau * k / 3) + y * math.sin(math.tau * k / 3)
        a, b = c - e * 104 + o * 66, W.unit(e * 474 + o * 200) * 546
        v = W.unit(b - a)
        L = np.linalg.norm(b - a)
        for i in range(9):
            w.part = "rope"
            w.plate(a + v * L * (i + 0.5) / 9, np.cross(v, o), v, (8, 8, L / 9 * 0.86), W.BLUE if i % 2 else A)
    for h in range(4):                                            # up it comes
        s = 0.12 + 0.13 * h
        r = 560 - 19 * h
        n = 7 + 6 * h
        for i in range(n):
            t = math.tau * (i + 0.5 * (h % 2)) / n
            u = W.unit(e + (x * math.cos(t) + y * math.sin(t)) * s)
            w.part = "heap"
            w.plate(u * r, W.unit(u + (x * math.cos(t) + y * math.sin(t)) * 0.30), np.cross(u, x * math.cos(t) + y * math.sin(t)), (60, 9, math.tau * 470 * s / n * 0.93), A if h % 2 == 0 else W.BLUE)


def shore(w):
    for i in range(15):
        d, f, p = ring(0.55 + 0.385 * i, 0.72 + 0.10 * (i % 2))
        round_tree(w, d * 526, d, 1.0, (C, B)[i % 2])
    for i in range(9):                                            # boats, sitting in the mud until it comes back
        d, f, p = ring(0.5 + 0.63 * i, -0.02 - 0.10 * (i % 2))
        if d @ X > 0.93:
            continue
        v = W.unit(f + p * 0.4)
        s = np.cross(d, v)
        n = W.unit(d + s * 0.35 * (1 if i % 2 else -1))
        c = d * (rise(d) + 26)
        w.part = "boat"
        for z in (-1, 1):
            w.plate(c + np.cross(n, v) * z * 24, W.unit(np.cross(n, v) * z - n * 0.5), v, (34, 9, 108), (C, B)[i % 2])
        w.plate(c + n * 9, n, v, (34, 7, 80), W.BLUE)
        w.plate(c + n * 62, v, n, (8, 8, 92), W.BLUE)
    for i in range(26):
        d, f, p = ring(math.tau * i / 26, -0.22 - 0.30 * (i % 3) / 2)
        w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def sea(w):
    def paint(d, i, h):
        a = float(d @ Z)
        if a > DAM + 0.03:
            return ("pond", A if (i + h) % 3 else W.BLUE, a > 0.8 and (i + h) % 4 == 0, 0)
        return ("mud", (B, W.BLUE, B, C)[(i // 2 + h // 2) % 4], (i + 2 * h) % 9 == 0, 0)
    ground(w, rise, 28, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mill(w)
    moon(w)
    dam(w)
    shore(w)
    sea(w)
    core(w)
    air.fill(w, "barrel", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="wheel")
    land.first(w, "people", "sack", "rope", "wheel", "paddle", "gate", "post", "house", "roof", "moon", "rush", "heap", "stone", "boat", "trunk", "leaf", "pond", "mud", "core")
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
    "whole": look(X * 900 + Z * 520 + Y * 330, X * 300, 106, Z),
    "mill": look(X * 900 - Z * 210 + Y * 170, X * 640 + Z * 170, 104, X),
    "gate": look(ring(math.tau * 7 / N, 0.72)[0] * 640, ring(math.tau * 7 / N)[0] * 520, 104, ring(math.tau * 7 / N)[0]),
    "moon": look(X * 520 - Z * 780 + Y * 420, X * 480 - Z * 660, 106, -Z),
    "dam": look(ring(0.50, 0.30)[0] * 660, ring(1.1, 0.28)[0] * 560, 106, ring(0.8)[0]),
    "far": look(-X * 700 - Z * 620 + Y * 420, Z * 60, 106, Y),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Factory", "cytoplasm": ("Threshing", "layers"), "sky": "Moonroad"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zanclus", "Time", 4), ("EagleRay", "Space", 2), ("Parthenope", "Mass", 4), ("Hammerhead", "Charge", 2), ("Chelmon", "Time", 4))]
HIVES = []
