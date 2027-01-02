"""A palace on top of a rock with a lion's feet for a door.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lionrock"
SEED = 3976
NAME = "You Go In Between the Toes"
DESCRIPTION = "A sheer rock with gardens on top, and two giant stone paws at the bottom of the only stairs."
ORIGIN = {
    "maker": "a king who did not get on with his brother",
    "today": "a palace where nobody can visit",
    "needs": "the rest of the lion",
}
G0 = 456.0
H = W.frame([0.94, 0.26, 0.21], [-0.27, 0.96, 0.04])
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

HIGH = 330.0


def rise(d):
    return 467 + 4 * math.sin(6 * (d @ X) + 1) * math.sin(5 * (d @ Y))


def ring(a):
    return X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)


def girth(t, a):
    """Straight up, and a bit wider at the top, which nobody likes on the way up."""
    r = 214 + 34 * t ** 3 + 15 * math.sin(3 * a + 1) + 9 * math.sin(7 * a + 3 * t) - 12 * math.sin(math.pi * t)
    return r


def face(t, a, up=0.0):
    r = girth(t, a)
    z0 = math.sqrt(max(0.0, 460 ** 2 - r * r))
    return Z * (z0 + (800 - z0) * t) + ring(a)[0] * (r + up)


def rock(w):
    m = 9
    for h in range(m):
        t = (h + 0.5) / m
        n = 27
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            if abs(math.atan2(math.sin(a), math.cos(a))) < 0.30 and h < 4:
                continue
            o, s = ring(a)
            w.part = "rock"
            w.plate(face(t, a), W.unit(o + Z * 0.12 * math.sin(5 * i + h) + s * 0.12 * math.cos(3 * i)), Z, (math.tau * girth(t, a) / n * 0.95, 19, 41), (C, C, B, W.BLUE)[(h + int(2 + 2 * math.sin(2 * a + 1))) % 4])


def paws(w):
    """Each toe is about the size of a bus."""
    for s in (-1, 1):
        for k in range(3):
            y = s * (100 + 80 * k)
            for i in range(6):
                q = 0.47 + 0.115 * i
                R = (44, 43, 42, 44, 45, 36)[i] + (4 if k == 1 else 0)
                d = W.unit((Z * math.cos(q) + X * math.sin(q)) * 466 + Y * y)
                f = turned(d, X * math.cos(q) - Z * math.sin(q))
                g = np.cross(d, f)
                c = d * (466 + R * 0.62)
                for j in range(8):
                    b = math.tau * j / 8
                    o = g * math.sin(b) + d * math.cos(b)
                    if o @ d < -0.5:
                        continue
                    w.part = "paw"
                    w.plate(c + o * R, W.unit(o + f * (0.6 if i == 5 else 0)), f, (R * 0.72, 13, 51), C)
            w.part = "claw"
            for i in range(3):
                w.plate(c + f * (42 + 19 * i) - d * (4 + 11 * i), W.unit(d + f * 0.5), W.unit(f - d * 0.5), (32 - 8 * i, 24 - 6 * i, 25), A)
    for i in range(16):                                           # and in between them, the stairs. There are twelve hundred
        t = i / 16
        x = 420 - 205 * t
        z0 = math.sqrt(max(0, 466 ** 2 - min(x, 465) ** 2))
        w.part = "stair"
        w.plate(X * x + Z * max(z0 + 8, 210 + 330 * t), Z, Y, (17, 21, 94), A if i % 2 else W.BLUE)


def stairs(w):
    """After that they are only nailed on."""
    n = 74
    for i in range(n):
        t = 0.44 + 0.55 * i / n
        a = 0.12 + 1.35 * math.tau * i / n
        o, s = ring(a)
        p = face(t, a, 27)
        w.part = "stair"
        w.plate(p, Z, o, (math.tau * 1.35 * 235 / n * 0.86, 8, 44), A)
        if i % 2 == 0:
            w.part = "rail"
            w.plate(p + o * 20 + Z * 22, o, Z, (5, 5, 40), W.BLUE)
        if i % 12 == 5:
            w.part = "people"
            person(w, p + Z * 4 + o * 4, Z, s if i % 24 == 5 else -s, (B, A)[i // 12 % 2], C if i // 12 % 2 else A, ((0.6, 1.4), (2.9, 0.5), (0.5, 0.5))[i // 12 % 3], 0.6)


def palace(w):
    """There is a swimming pool. There would be."""
    for i in range(9):
        for j in range(9):
            x, y = -200 + 50 * i, -200 + 50 * j
            r = math.hypot(x, y)
            a = math.atan2(y, x)
            if r > girth(1.0, a) - 22:
                continue
            w.part = "top"
            pool = 1 <= i <= 3 and 2 <= j <= 5
            w.plate(Z * (803 if not pool else 796) + X * x + Y * y, Z, X, (48, 13, 48), A if pool else (W.BLUE if (i + j) % 2 else B))
    for k, (x, y, W2, L, H) in enumerate(((70, 40, 96, 130, 62), (60, -100, 70, 96, 46), (-60, -130, 84, 74, 54), (-30, 160, 118, 58, 44))):
        c = Z * 812 + X * x + Y * y
        for tier in range(3 if k == 0 else 2):
            f = 1 - 0.28 * tier
            z = (H + 26) * tier
            for i in range(4):
                for s in (-1, 1):
                    w.part = "pillar"
                    w.plate(c + X * s * W2 * 0.42 * f + Y * (-0.42 + 0.28 * i) * L * f + Z * (z + H / 2), X, Z, (11, 11, H), A if (i + tier) % 2 else W.BLUE)
            w.part = "wall"
            w.plate(c + Z * (z + H / 2), X, Y, (H * 0.94, W2 * 0.42 * f, L * 0.62 * f), W.BLUE)
            for s in (-1, 1):
                w.part = "roof"
                w.plate(c + X * s * W2 * 0.29 * f + Z * (z + H + 13), W.unit(Z + X * s * 0.5), Y, (W2 * 0.62 * f, 9, L * 1.06 * f), C)
    for k in range(7):
        a = 1.9 + 0.42 * k
        o, s = ring(a)
        p = Z * 812 + o * (girth(1, a) - 44)
        if k % 2:
            round_tree(w, p, Z, 0.72, A)
        else:
            w.part = "people"
            person(w, p, Z, o if k % 4 else -o, (B, C)[k // 2 % 2], A, ((0.5, 1.9), (1.6, 1.6))[k // 2 % 2], 0.66)
    w.part = "people"                                             # he is looking to see if that is his brother
    person(w, Z * 812 + X * (girth(1, 0.1) - 30), Z, X, C, A, (0.5, 2.0), 1.0)


def ladies(w):
    """There are twenty-one left, painted on the way up. There were five hundred, and they all had flowers."""
    for k in range(9):
        a = 1.5 + 0.40 * k
        t = 0.55 + 0.05 * math.sin(2 * k)
        o, s = ring(a)
        c = face(t, a, 19)
        w.part = "paint"
        w.plate(c + Z * 36, o, Z, (20, 7, 20), A)
        w.plate(c + Z * 54, o, s, (15, 7, 30), C if k % 2 else B)
        w.plate(c, o, Z, (33, 7, 46), A if k % 2 else W.BLUE)
        for g in (-1, 1):
            w.plate(c + s * g * 27 + Z * 6, o, W.unit(s * g + Z * (0.7 if g > 0 else -0.6)), (9, 7, 30), A)
        w.plate(c + s * 42 + Z * 25, o, Z, (17, 8, 17), C)


def gardens(w):
    """Water gardens, all perfectly square, and all still working."""
    for d in W.fibonacci(240):
        x, y, z = d @ X, d @ Y, d @ Z
        if z > 0.55 or (x > 0.5 and z > 0.1):
            continue
        k = int((x + 1) * 40 + (y + 1) * 17) % 5
        c = d * (rise(d) + 3)
        if abs(y) < 0.36 and x > 0:
            if k == 0:
                w.part = "jet"
                for h in range(3):
                    w.plate(c + d * (24 + 34 * h), W.tangent_pair(d)[0], d, (13 - 3 * h, 13 - 3 * h, 32), A if h % 2 else W.BLUE)
            continue
        if k == 1:
            w.sow(c, d, (W.BED, W.CLIMB, W.LEDGE)[int((z + 1) * 9) % 3])
        elif k in (2, 4):
            round_tree(w, c, d, 1.15, B if k == 2 else A)


def floor(w):
    def paint(d, i, h):
        x, y = d @ X, d @ Y
        if x > 0 and abs(y) < 0.40:
            if abs(y) < 0.06 or abs(y) > 0.33:
                return ("path", C, False, 0)
            return ("pool", A if int((d @ Z + 1) * 7) % 2 else W.BLUE, False, 0)
        return ("wood", (B, W.BLUE, A)[(i + h) % 3], False, 0)
    ground(w, rise, 32, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    palace(w)
    paws(w)
    stairs(w)
    ladies(w)
    rock(w)
    gardens(w)
    floor(w)
    core(w)
    air.fill(w, "palm", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="lantern")
    land.first(w, "people", "claw", "paw", "stair", "rail", "paint", "roof", "wall", "pillar", "trunk", "leaf", "jet", "top", "rock", "path", "pool", "wood", "core")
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
    "whole": look(X * 930 + Z * 660 - Y * 330, Z * 560, 106, Z),
    "paws": look(X * 860 + Z * 560 + Y * 60, X * 300 + Z * 430, 104, Z),
    "up": look(face(0.5, 2.2, 260), face(0.62, 2.5, 20), 106, Z),
    "top": look(Z * 1120 - X * 330 - Y * 160, Z * 820 + X * 40, 104, Z),
    "water": look(X * 930 - Z * 260 + Y * 200, X * 440, 104, Z),
    "far": look(-X * 860 + Y * 560 + Z * 420, Z * 330, 108, Z),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Justthefringe", "cytoplasm": ("Coronation", "clumps"), "sky": "Highplace"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "RockJasmine", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 1.2},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Weta", "Charge", 4), ("Kentrosaurus", "Space", 2), ("Pterosaur", "Space", 2), ("Leopard", "Mass", 1), ("Hedgehog", "Time", 3))]
HIVES = []
