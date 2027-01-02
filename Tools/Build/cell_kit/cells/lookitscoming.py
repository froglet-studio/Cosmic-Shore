"""A great stone calendar on a hill, thirteen towers in a row like teeth, and the sun gets up behind a different one every week.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lookitscoming"
SEED = 3943
NAME = "It Got Up Behind the Fourth One"
DESCRIPTION = "They did not have any paper. So they built thirteen towers in a row along the top of the hill, like the teeth on a comb, and they made one step to stand on, over here, with a wall behind it. Then every morning you go and stand there and you look. In the summer it gets up at that end. In the winter it gets up at this end. In the middle it goes along, one gap every ten days, and that is how you know when to put the beans in. It is the biggest ruler in the world and it only measures one thing. When it gets to the last one it stops, and has a think, and everybody holds hands and is a bit worried, and then it comes back. It has always come back. It is two thousand and three hundred years old and it is wrong by two days, and it is the sun that has moved."
ORIGIN = {
    "maker": "a hill and a bit of patience",
    "today": "the biggest ruler in the world",
    "needs": "a second look in two thousand years",
}
G0 = 456.0
H = W.frame([0.13, 0.97, -0.21], [0.97, -0.09, 0.22])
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


RIDGE, STAND = 0.30, -0.42
FORT = dirn(math.pi - 0.25, 0.25)


def rise(d):
    lat = math.asin(max(-1, min(1, float(d @ Y))))
    q = math.atan2(d @ Z, d @ X)
    r = math.exp(-((lat - RIDGE) / 0.115) ** 2) * smooth(1.25, 0.85, abs(q))
    g = math.acos(max(-1, min(1, float(d @ FORT))))
    return 474 + 92 * r * (1 + 0.10 * math.sin(9 * q)) + 66 * smooth(0.52, 0.30, g) + 4 * math.sin(7 * (d @ X) + 2) * math.sin(6 * (d @ Z))


def teeth(w):
    """Thirteen, and a gap is ten days."""
    for k in range(13):
        q = -0.84 + 0.14 * k
        d = dirn(q, RIDGE + 0.018 * math.sin(1.1 * k))
        f = W.unit(frame(q)[1] - d * (frame(q)[1] @ d))
        s = np.cross(d, f)
        s = s if s @ Y > 0 else -s
        c = d * (rise(d) + 2)
        H = 82 + 20 * math.sin(math.pi * k / 12) + 6 * (k % 2)
        hue = C if k % 2 == 0 else B
        for h in range(3):
            y = H * (h + 0.5) / 3
            t = 1 - 0.05 * h
            for z in (-1, 1):
                w.part = "tooth"
                w.plate(c + f * z * 21 * t + d * y, W.unit(f * z + d * 0.08), s, (H / 3 * 0.95, 10, 84 * t), hue if h != 1 else W.BLUE)
                w.plate(c + s * z * 45 * t + d * y, W.unit(s * z + d * 0.08), f, (H / 3 * 0.95, 10, 32 * t), hue)
        w.part = "tooth"
        w.plate(c + d * (H + 4), d, s, (44, 9, 90), hue)
        for z in (-1, 1):                                         # a stair on both sides, for somebody to go up and look
            for g in range(4):
                w.part = "stair"
                w.plate(c + s * z * (102 - 13 * g) + d * (8 + H * 0.24 * g), d, f, (13, 9, 22), A)


def sun(w):
    """It got up behind the fourth one."""
    q = -0.84 + 0.14 * 3.5
    c = dirn(q, 0.74) * 905
    u, f = W.unit(c), frame(q)[1]
    s = np.cross(u, f)
    R = 104
    for h in range(9):
        t = math.pi * ((h + 0.5) / 9 - 0.5)
        n = max(5, round(math.tau * R * math.cos(t) / 40))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = (f * math.cos(a) + s * math.sin(a)) * math.cos(t) + u * math.sin(t)
            w.part = "sun"
            w.plate(c + o * R, o, np.cross(u, o), (math.pi * R / 9 * 0.95, 9, math.tau * R * math.cos(t) / n * 0.94), C)
    look = W.unit(dirn(q, STAND) * 560 - c)                       # and out it comes, over the teeth
    x = W.unit(f - look * (f @ look))
    y = np.cross(look, x)
    for i in range(16):
        a = math.tau * i / 16
        o = x * math.cos(a) + y * math.sin(a)
        for g in range(2 + i % 2):
            w.part = "ray"
            w.plate(c + o * (146 + 46 * g), look, o, (19 - 5 * g, 7, 40), C if (i + g) % 2 else A)


def watcher(w):
    """They made one step to stand on, over here, with a wall behind it."""
    q = -0.10
    d = dirn(q, STAND)
    f = W.unit(Y - d * (Y @ d))
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    for h in range(3):
        w.part = "step"
        w.plate(c + d * (8 + 13 * h), d, s, (150 - 40 * h, 11, 170 - 44 * h), (B, W.BLUE, C)[h])
    for i in range(7):
        w.part = "wall"
        for h in range(3):
            w.plate(c - f * 92 + s * (-132 + 44 * i) + d * (16 + 31 * h), f, s, (29, 13, 42), B if (i + h) % 2 else W.BLUE)
    w.part = "people"
    person(w, c + d * 41, d, f, A, C, (2.7, 0.4), 1.15)
    for i in range(17):                                           # everybody holds hands and is a bit worried
        a = math.pi * (i / 16) * 1.0 - math.pi * 0.0
        o = s * math.cos(a) + f * math.sin(a)
        u = W.unit(c + o * 190)
        w.part = "people"
        person(w, u * (rise(u) + 6), u, W.unit(f - u * (f @ u)), (B, A, C)[i % 3], W.BLUE, (1.57, 1.57), 0.78)
    w.part = "bean"                                               # that is how you know
    for i in range(48):
        u = dirn(-1.25 + 0.115 * (i % 12) + 1.55 * (i % 12 > 5), STAND - 0.30 - 0.105 * (i // 12))
        x, y = W.tangent_pair(u)
        b = u * (rise(u) + 6)
        w.plate(b + u * 24, x, u, (5, 5, 46), W.BLUE)
        for g in (-1, 1):
            w.plate(b + u * (26 + 9 * g) + x * g * 10, W.unit(u + x * g * 0.8), y, (17, 4, 21), A)


def fort(w):
    """Three walls, one inside the next. Nobody knows what it was keeping out."""
    x, y = W.tangent_pair(FORT)
    for k, R in enumerate((176, 128, 82)):
        n = round(math.tau * R / 36)
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            if (i + 2 * k) % (n // 4) == 0:
                continue
            o = x * math.cos(a) * 1.14 + y * math.sin(a) * 0.88
            u = W.unit(FORT * 540 + o * R)
            t = W.unit(-x * math.sin(a) * 1.14 + y * math.cos(a) * 0.88)
            for h in range(2 + (k > 0)):
                w.part = "wall"
                w.plate(u * (rise(u) + 18 + 27 * h), W.unit(np.cross(u, t)), t, (26, 14, math.tau * R / n * 0.92), (B, C, B)[k] if h % 2 == 0 else W.BLUE)
    for z in (-1, 1):
        c = W.unit(FORT * 540 + x * z * 36)
        for h in range(4):
            for j in range(8):
                a = math.tau * j / 8
                o = x * math.cos(a) + y * math.sin(a)
                w.part = "wall"
                w.plate(c * (rise(c) + 18 + 28 * h) + o * 25, o, c, (18, 9, 27), A if h % 2 else C)


def llamas(w):
    for i in range(16):
        q, z = 1.15 + 0.31 * i, -0.52 + 0.36 * math.sin(1.9 * i)
        d = dirn(q, z)
        if d @ FORT > 0.86 or (abs(q % math.tau) < 1.3 and z > -0.2):
            continue
        x, y = W.tangent_pair(d)
        f = x * math.cos(1.3 * i) + y * math.sin(1.3 * i)
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        hue = (A, C, B)[i % 3]
        w.part = "llama"
        w.plate(c + d * 46, d, f, (25, 25, 52), hue)
        for g in (-18, 18):
            for z in (-1, 1):
                w.plate(c + f * g + s * z * 8 + d * 17, f, d, (7, 7, 32), W.BLUE)
        w.plate(c + f * 32 + d * 77, f, d, (13, 13, 44), hue)
        w.plate(c + f * 42 + d * 104, d, f, (13, 13, 27), hue)
        for z in (-1, 1):
            w.plate(c + f * 32 + d * 119 + s * z * 5, f, d, (4, 4, 15), C if hue != C else A)
        w.plate(c + d * 66, d, s, (22, 13, 36), C if hue != C else A)


def desert(w):
    def paint(d, i, h):
        r = rise(d)
        lat = d @ Y
        if r > 520:
            return ("hill", B if (i + h) % 3 else W.BLUE, False, 0)
        if lat < -0.58 and d @ X > 0.05:
            return ("field", A if h % 2 else W.BLUE, False, 0)
        if abs(lat + 0.16 - 0.10 * math.sin(2 * math.atan2(d @ Z, d @ X))) < 0.055 and d @ X < 0.35:
            return ("river", A, False, 0)
        return ("sand", (C, W.BLUE, B, W.BLUE)[(i // 3 + h // 2) % 4], (i + 2 * h) % 6 == 0, 0)
    ground(w, rise, 34, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sun(w)
    teeth(w)
    watcher(w)
    fort(w)
    llamas(w)
    desert(w)
    core(w)
    air.fill(w, "clock", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "people", "sun", "ray", "tooth", "stair", "step", "wall", "bean", "llama", "river", "field", "hill", "sand", "core")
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
    "whole": look(dirn(-0.1, -0.62) * 1010, dirn(-0.15, 0.36) * 560, 106, Y),
    "stand": look(dirn(-0.06, STAND - 0.12) * 660, dirn(-0.25, 0.42) * 700, 106, dirn(-0.1, 0.1)),
    "teeth": look(dirn(-1.1, 0.34) * 700, dirn(-0.3, 0.33) * 650, 106, dirn(-0.7, 0.3)),
    "over": look(dirn(0.5, 0.95) * 800, dirn(-0.05, 0.25) * 590, 104, dirn(0.2, 0.5)),
    "fort": look(FORT * 880 - Y * 260, FORT * 540, 100, Y),
    "far": look(dirn(2.0, 0.5) * 1020, Y * 0, 106, Y),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Dragonsiege", "cytoplasm": ("Grain", "streams"), "sky": "Trilithons"}
FLORA = [
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Saguaro", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Upupa", "Charge", 4), ("Heloderma", "Mass", 4), ("DesertLocust", "Space", 4), ("Myrmecocystus", "Charge", 4))]
HIVES = []
