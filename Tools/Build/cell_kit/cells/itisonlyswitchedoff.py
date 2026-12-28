"""A lighthouse that is being moved back from the edge on rails, all in one piece, one push at a time.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisonlyswitchedoff"
SEED = 3937
NAME = "It Has Been Told to Move Back a Bit"
DESCRIPTION = "It used to be half a mile from the sea, and nobody moved it. The sea came to look. So now it is going for a walk. They dug underneath and put in a hundred jacks, and lifted it up the width of a hand, and slid in some rails, and rubbed them with soap. It is taller than twenty houses and it has never been anywhere. Five men push, and it goes as far as a boot, and then they stop and a man looks at a glass of water on the top step. Then they do it again. It takes twenty three days. A crowd has come with chairs. Behind it there is a long flat road where it has been, and a round hole that is already a pond. The keeper is still up there doing the windows. He says that the view is just the same but that his bicycle is now rather a long way away."
ORIGIN = {
    "maker": "a cliff that would not keep still",
    "today": "a tower that has gone for a walk",
    "needs": "a glass of water on the top step",
}
G0 = 456.0
H = W.frame([0.12, 0.98, 0.15], [0.97, -0.14, 0.18])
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


LAND, SEA = 548.0, 468.0
EDGE = 0.985                                                      # how far round from the sea the cliff is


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


def way(t):
    """t from the middle of the sea, over the edge and along the rails."""
    d = X * math.cos(t) + Y * math.sin(t)
    return d, -X * math.sin(t) + Y * math.cos(t)


def shore(d):
    a = math.atan2(d @ Z, d @ Y)
    return math.acos(max(-1, min(1, float(d @ X)))) - EDGE - 0.05 * math.sin(3 * a + 0.4) - 0.025 * math.sin(8 * a)


def tower(w):
    """All in one piece."""
    d, f = way(1.62)
    s = np.cross(d, f)
    g0 = LAND + 62
    for h in range(13):
        r = 78 - 2.9 * h
        n = 12
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e = f * math.cos(a) + s * math.sin(a)
            w.part = "door" if h == 0 and i == 6 else "window" if h % 4 == 3 and i % 4 == 0 else "tower"
            w.plate(d * (g0 + 15 + 28 * h) + e * r, W.unit(e + d * 0.10), d, (math.tau * r / n * 0.98, 11, 26.5), B if w.part == "door" else A if w.part == "window" else C if h // 2 % 2 == 0 else W.BLUE)
    t = g0 + 28 * 13
    for i in range(14):                                           # a balcony, and he is still doing the windows
        a = math.tau * i / 14
        e = f * math.cos(a) + s * math.sin(a)
        w.part = "balcony"
        w.plate(d * (t + 5) + e * 62, d, np.cross(d, e), (42, 8, 25), B)
        w.plate(d * (t + 31) + e * 80, e, np.cross(d, e), (7, 7, 35), C)
        w.plate(d * (t + 18) + e * 80, e, d, (5, 5, 20), W.BLUE)
    for i in range(8):
        a = math.tau * i / 8
        e = f * math.cos(a) + s * math.sin(a)
        w.part = "glass"
        w.plate(d * (t + 40) + e * 34, e, d, (8, 8, 60), B)
        w.part = "roof"
        w.plate(d * (t + 82) + e * 22, W.unit(e + d * 0.8), np.cross(d, e), (42, 8, 21), C)
        w.part = "lamp"
        if i % 2:
            w.plate(d * (t + 40) + e * 11, e, d, (15, 6, 40), A)
    w.part = "roof"
    w.plate(d * (t + 118), f, d, (9, 9, 42), W.BLUE)
    w.part = "people"
    person(w, d * (t + 10) + s * 55, d, -s, A, B, (2.6, 1.6), 0.62)


def cradle(w):
    """A hundred jacks, some rails, and soap."""
    d, f = way(1.62)
    s = np.cross(d, f)
    for i in range(7):
        x = -96 + 32 * i
        w.part = "beam"
        w.plate(d * (LAND + 53) + s * x, d, f, (15, 15, 226), B)
        w.plate(d * (LAND + 36) + f * x, d, s, (15, 15, 226), A)
        for z in range(4):
            w.part = "jack"
            w.plate(d * (LAND + 20) + f * x + s * (-81 + 54 * z), f, d, (13, 13, 16), C)
    m = 21
    for i in range(5, m):
        t = 1.12 + 0.052 * i
        u, g = way(t)
        w.part = "sleeper"
        w.plate(u * (LAND + 1), u, s, (17, 9, 236), W.BLUE if i % 2 else B)
        for z in (-81, -27, 27, 81):
            w.part = "track"
            w.plate(u * (LAND + 9) + s * z, u, g, (9, 7, 28), C)
    u, g = way(1.38)                                              # five men, and as far as a boot
    for i in range(5):
        z = -92 + 46 * i
        w.part = "ram"
        for h in range(3):
            w.plate(u * (LAND + 38) + s * z + g * (16 + 26 * h), u, g, (15 - 3 * h, 15 - 3 * h, 25), A if h % 2 else C)
        w.part = "people"
        person(w, u * (LAND + 14) + s * z - g * 26, u, g, (C, B)[i % 2], W.BLUE, (1.5, 1.5), 0.95)
    e, g = way(1.92)                                              # a man looks at a glass of water
    w.part = "people"
    person(w, e * (LAND + 14), e, -g, B, C, (2.6, 2.0), 1.0)


def hole(w):
    """It is already a pond."""
    u, g = way(1.13)
    s = np.cross(u, g)
    for i in range(14):
        a = math.tau * i / 14
        e = g * math.cos(a) + s * math.sin(a)
        for r, y, hue, t in ((92, 9, C, 0.3), (66, 5, A, 2.0)):
            if r > 90 and math.cos(a) > 0.75:
                continue
            w.part = "pond"
            w.plate(u * (LAND + y) + e * r, W.unit(u + e * (0.8 if r > 90 else 0)), np.cross(u, e), (22, 11, math.tau * r / 14 * 0.93), hue)
    w.plate(u * (LAND + 5), u, g, (70, 9, 70), W.BLUE)
    for i in range(3):
        c = u * (LAND + 14) + g * (-20 + 22 * i) + s * (18 * (i % 2))
        w.part = "duck"
        w.plate(c + u * 6, u, s, (13, 12, 24), B)
        w.plate(c + u * 17 + s * 12, s, u, (10, 9, 14), C)


def crowd(w):
    """With chairs."""
    for i in range(20):
        z = 1 if i % 2 else -1
        t = 1.36 + 0.062 * (i // 2)
        d = W.unit(way(t)[0] + Z * z * (0.36 + 0.09 * (i // 2 % 2)))
        f = W.unit(-Z * z - d * (-Z * z @ d))
        s = np.cross(d, f)
        c = d * (LAND + 6)
        w.part = "chair"
        w.plate(c + d * 25, d, f, (32, 6, 28), (C, A, B)[i % 3])
        w.plate(c + d * 45 - f * 15, f, d, (32, 6, 42), (C, A, B)[i % 3])
        w.part = "people"
        person(w, c + d * 27 - f * 1, d, f, (A, B, C)[i % 3], W.BLUE, (2.8, 2.8) if i % 5 == 0 else (0.7, 0.7), 0.72)
    d = W.unit(way(1.10)[0] - Z * 0.42)                           # the keeper's, and it is a long way away
    x, y = W.tangent_pair(d)
    f = W.unit(Y - d * (Y @ d))
    cottage(w, d * (LAND + 6), d, f, 1.25, B, C)
    c = d * (LAND + 26) + np.cross(d, f) * 74
    for z in (-1, 1):
        for j in range(8):
            a = math.tau * j / 8
            e = f * math.cos(a) + d * math.sin(a)
            w.part = "bicycle"
            w.plate(c + f * z * 27 + e * 17, e, np.cross(np.cross(d, f), e), (5, 5, 12), C)
    w.plate(c + d * 16, np.cross(d, f), f, (6, 6, 46), A)
    w.plate(c + d * 34 + f * 16, f, np.cross(d, f), (6, 6, 26), A)


def cliff(w):
    n = 74
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        o = Y * math.cos(a) + Z * math.sin(a)
        t = EDGE
        for _ in range(3):
            t -= shore(X * math.cos(t) + o * math.sin(t))
        s = -Y * math.sin(a) + Z * math.cos(a)
        for h in range(4):
            q = t - 0.030 + 0.012 * h
            d = X * math.cos(q) + o * math.sin(q)
            w.part = "cliff"
            w.plate(d * (SEA + 14 + 22 * h) + s * 0, W.unit(d * 0.35 + (X * math.sin(q) - o * math.cos(q))), s, (23, 15, math.tau * math.sin(q) * 510 / n * (0.97 if (i + h) % 2 else 1.0)), (C, W.BLUE, C, B)[h])
        if i % 6 == 0:                                            # bits of the garden
            q = t - 0.13
            d = X * math.cos(q) + o * math.sin(q)
            w.part = "boulder"
            for z in (-1, 1):
                w.plate(d * (SEA + 16) + s * z * 13, W.unit(s * z + d * 0.7), W.unit(o - d * (o @ d)), (30, 17, 38), B)


def gulls_and_boats(w):
    for i in range(9):
        a = 2.39996 * i
        q = 0.16 + 0.075 * i
        d = W.unit(X * math.cos(q) + (Y * math.cos(a) + Z * math.sin(a)) * math.sin(q))
        x, y = W.tangent_pair(d)
        f = x * math.cos(a) + y * math.sin(a)
        s = np.cross(d, f)
        c = d * (SEA + 10)
        hue = (A, C, B)[i % 3]
        w.part = "boat"
        for z in (-1, 1):
            w.plate(c + s * z * 17 + d * 10, W.unit(s * z - d * 0.4), f, (27, 7, 84), hue)
        w.plate(c - f * 45 + d * 12, f, s, (24, 7, 28), hue)
        w.plate(c + d * 72, s, d, (6, 6, 110), W.BLUE)
        w.part = "sail"
        for h in range(4):
            w.plate(c + d * (34 + 26 * h) - f * (24 - 5 * h), W.unit(s + f * 0.2), d, (46 - 11 * h, 5, 25), C if hue != C else A)
    for i in range(14):
        d = W.unit(way(0.75 + 0.07 * i)[0] + Z * 0.5 * math.sin(2.3 * i))
        x, y = W.tangent_pair(d)
        f = x * math.cos(i) + y * math.sin(i)
        s = np.cross(d, f)
        c = d * (720 + 27 * (i % 5))
        w.part = "gull"
        w.plate(c, d, f, (10, 9, 34), W.BLUE)
        for z in (-1, 1):
            w.plate(c + s * z * 19 + d * 5, W.unit(d - s * z * 0.4), s, (13, 4, 29), A)
            w.plate(c + s * z * 45 + d * 7, W.unit(d + s * z * 0.35), W.unit(s * z - f * 0.3), (10, 4, 26), A)


def rise(d):
    q = shore(d)
    if q > -0.02:
        return LAND - 6 + 10 * math.sin(6 * (d @ X) + 1) * math.sin(5 * (d @ Z)) * smooth(0.55, 0.9, q)
    return SEA + 5 * math.sin(19 * q) + 2 * math.sin(13 * (d @ Z))


def ground_and_sea(w):
    def paint(d, i, h):
        q = shore(d)
        if -0.045 < q < 0.03:
            return None
        if q < 0:
            return ("sea", A if math.sin(19 * q) > -0.1 else W.BLUE, False, 0)
        if abs(d @ Z) < 0.24 and d @ Y > 0.3:
            return ("path", W.BLUE, False, 0)
        return ("grass", (B, A, W.BLUE)[(i // 3 + h // 2) % 3], (i + 2 * h) % 7 == 0, 0)
    ground(w, rise, 32, paint)
    for i in range(36):
        v = W.fibonacci(36)[i]
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if shore(d) < 0.2 or (d @ Y > 0.55 and abs(d @ Z) < 0.62):
            continue
        round_tree(w, d * (rise(d) + 6), d, 0.8 + 0.4 * ((i * 0.618) % 1), (A, B, C)[i % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    tower(w)
    cradle(w)
    hole(w)
    crowd(w)
    cliff(w)
    gulls_and_boats(w)
    ground_and_sea(w)
    core(w)
    air.fill(w, "lamp", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "people", "lamp", "glass", "window", "door", "tower", "balcony", "jack", "beam", "track", "sleeper", "ram", "pond", "duck", "chair", "bicycle", "house", "roof", "trunk", "leaf", "sail", "boat", "gull", "boulder", "cliff", "path", "sea", "grass", "core")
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
    "whole": look(W.unit(X * 0.62 + Y * 0.45 + Z * 0.62) * 1060, Y * 360, 106, Y),
    "push": look(way(1.18)[0] * 640 + Z * 220, way(1.55)[0] * 640, 104, way(1.3)[0]),
    "rails": look(way(1.02)[0] * 650, way(1.62)[0] * 690, 104, way(1.2)[0]),
    "top": look(way(1.62)[0] * 1080 - Z * 160 + X * 120, way(1.62)[0] * 900, 100, way(1.62)[0]),
    "cliff": look(way(0.55)[0] * 640 + Z * 160, way(1.25)[0] * 600, 106, way(0.9)[0]),
    "far": look(W.unit(-X * 0.5 + Y * 0.55 - Z * 0.65) * 1050, Y * 200, 106, Y),
}
PARTS = {"nucleus": "Lamp", "membrane": "Buoys", "cytoplasm": ("Feather", "clumps"), "sky": "Comeforsomebody"}
FLORA = [
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WhaleShark", "Charge", 2), ("Lybia", "Space", 4), ("Wobbegong", "Time", 4), ("Hymenocera", "Mass", 4), ("AngelShark", "Mass", 4))]
HIVES = []
