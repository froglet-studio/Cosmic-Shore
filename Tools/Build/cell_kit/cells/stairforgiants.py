"""A valley of flat topped mountains standing up like tables with the cloth still on.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stairforgiants"
SEED = 3950
NAME = "Somebody Has Left the Table Laid"
DESCRIPTION = "Flat-topped table mountains with cliffs all round, waterfalls off the edges and cloud lying on the top like a cloth."
ORIGIN = {
    "maker": "rain, and a great deal of time off",
    "today": "an island in the sky with its own frogs",
    "needs": "a much longer runway",
}
G0 = 456.0
H = W.frame([0.13, 0.96, 0.25], [0.97, -0.16, -0.18])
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

TABLES = [(c, 118 + 17 * ((i * 5) % 4), 690 + 62 * ((i * 3) % 5)) for i, c in enumerate(W.fibonacci(9))]
AWAY = 3


def rise(d):
    return 468 + 6 * math.sin(7 * (d @ X)) * math.sin(6 * (d @ Z)) + 4 * math.sin(11 * (d @ Y))


def edge(k, a):
    """How far it is from the middle to the edge, that way. They are none of them round."""
    return TABLES[k][1] * (1 + 0.17 * math.sin(3 * a + k) + 0.10 * math.sin(5 * a + 2 * k))


def table(w, k):
    c, R, T = TABLES[k]
    x, y = W.tangent_pair(c)
    hue = (C, B, C)[k % 3]
    n = round(math.tau * R / 40)
    m = max(4, round((T - 480) / 48))
    for i in range(n):                                            # straight down, on every side
        a = math.tau * i / n
        o = x * math.cos(a) + y * math.sin(a)
        e = 0.05
        q = (x * math.cos(a + e) + y * math.sin(a + e)) * edge(k, a + e) - (x * math.cos(a - e) + y * math.sin(a - e)) * edge(k, a - e)
        t = W.unit(q)
        nn = W.unit(np.cross(t, c))
        nn = nn if nn @ o > 0 else -nn
        wide = np.linalg.norm(q) / (2 * e) * math.tau / n
        foot = 452 - (edge(k, a) ** 2) / 1000
        for h in range(m):
            y0 = foot + (T - 6 - foot) * (h + 0.5) / m
            out = 5 * math.sin(2.1 * h + k) + (13 if h == 0 else 0)
            w.part = "cliff"
            w.plate(c * y0 + o * (edge(k, a) + out), nn, t, ((T - 6 - foot) / m * 0.95, 14, wide * 0.95), hue if (h + (i % 7 == 0)) % 3 else W.BLUE)
    g = 44                                                        # and as flat as anything on the top
    for i in range(-6, 7):
        for j in range(-6, 7):
            u, v = (i + 0.5 * (j % 2)) * g, j * g
            r, a = math.hypot(u, v), math.atan2(v, u)
            if r > edge(k, a) - 18:
                continue
            w.part = "top"
            w.plate(c * (T + 2 * math.sin(i + 2 * j)) + x * u + y * v, c, x, (g * 0.94, 9, g * 0.94), A if (i * i + j + k) % 3 else W.BLUE)


def life(w, k):
    """Nobody up here has met anybody from the next one."""
    c, R, T = TABLES[k]
    x, y = W.tangent_pair(c)
    for i in range(7):
        a = 2.39996 * i + k
        r = (0.30 + 0.09 * i) * R * 0.86
        p = c * (T + 5) + (x * math.cos(a) + y * math.sin(a)) * r
        if k == AWAY and i in (0, 1, 2):
            continue
        if i % 7 in (1, 4, 6):
            w.sow(p, c, (W.BED, W.CLIMB, W.LEDGE)[(i + k) % 3])
        elif k % 3 == 0:
            round_tree(w, p, c, 0.75, C)
        elif k % 3 == 1:                                          # these have only got one leaf each and are very proud of it
            w.part = "plant"
            w.plate(p + c * 28, x, c, (8, 8, 54), W.BLUE)
            w.plate(p + c * 60, W.unit(c + x * math.cos(a) * 0.4), y, (44, 7, 44), C)
        else:
            w.part = "plant"
            for h in range(4):
                w.plate(p + c * (9 + 19 * h), c, x * math.cos(h) + y * math.sin(h), (36 - 7 * h, 13, 36 - 7 * h), B if h % 2 else C)


def falls(w):
    """It is so far down that it has stopped being water by the time it arrives."""
    for k in range(9):
        c, R, T = TABLES[k]
        x, y = W.tangent_pair(c)
        for j in range(2 if k % 2 else 1):
            a = 1.3 * k + 2.6 * j
            o = x * math.cos(a) + y * math.sin(a)
            t = -x * math.sin(a) + y * math.cos(a)
            E = edge(k, a) + 24
            H = T - 478
            n = round(H / 34)
            w.part = "fall"
            w.plate(c * (T + 12) + o * (E - 34), c, o, (32, 8, 58), A)
            for i in range(n):
                f = (i + 0.5) / n
                if f > 0.9:
                    continue
                for z in ((0,) if f < 0.45 else (-1, 1)):
                    w.plate(c * (T + 4 - H * f) + o * (E + 16 * f) + t * z * (9 + 15 * f), W.unit(o + t * z * 0.3), c, ((30 - 6 * f) if z == 0 else 17 - 7 * f, 7, H / n * (0.93 - 0.35 * f)), A if (i + j) % 3 else W.BLUE)


def aeroplane(w):
    """The ground was softer than it looked."""
    c, R, T = TABLES[AWAY]
    x, y = W.tangent_pair(c)
    u = W.unit(c * 0.90 - x * 0.44)                               # tail up
    f = W.unit(x - u * (x @ u))
    f = f if f @ x > 0 else -f
    s = np.cross(u, f)
    p = c * (T + 38) - x * 8
    w.part = "plane"
    for i, r in enumerate((15, 20, 20, 16, 12, 8)):
        for j in range(6):
            o = u * math.cos(math.tau * (j + 0.5) / 6) + s * math.sin(math.tau * (j + 0.5) / 6)
            w.plate(p + f * (44 - 25 * i) + o * r, o, f, (r * 1.02, 6, 24), C if i % 2 == 0 else W.BLUE)
    for z in (-1, 1):
        for i in range(3):
            w.plate(p + s * z * (42 + 34 * i) + u * 20 + f * 12, u, s, (40 - 5 * i, 6, 32), C if i != 1 else W.BLUE)
        w.plate(p - f * 86 + s * z * 23 + u * 6, u, s, (22, 5, 32), B)
        w.plate(p + f * 62 + u * z * 22, W.unit(f + s * 0.4), u, (9, 5, 36), A)
    w.plate(p - f * 88 + u * 27, s, u, (24, 5, 32), B)
    w.part = "people"                                             # four of them, and it took eleven days
    for i in range(4):
        a = 2.2 + 0.42 * i
        o = x * math.cos(a) + y * math.sin(a)
        person(w, c * (T + 5) + o * (edge(AWAY, a) - 36), c, W.unit(-o if i == 0 else o), (C, B, C, B)[i], W.BLUE, ((2.6, 2.6), (0.6, 0.6), (1.2, 0.6), (0.5, 0.5))[i], 0.72)


def cloth(w):
    """Somebody has put a cloth on this one."""
    for k in (1, 6):
        c, R, T = TABLES[k]
        x, y = W.tangent_pair(c)
        for h in range(5):
            n = round(math.tau * R / 46)
            for i in range(n):
                a = math.tau * (i + 0.5 * (h % 2)) / n
                if h > 2 + 1.6 * math.sin(4 * a + k):
                    continue
                o = x * math.cos(a) + y * math.sin(a)
                r = edge(k, a) + (-22, 24, 36, 38, 32)[h]
                z = (50, 40, 6, -32, -70)[h]
                w.part = "cloud"
                w.plate(c * (T + z) + o * r, W.unit(o * (0.1, 0.8, 2, 3, 3)[h] + c), np.cross(c, o), (42, 9, math.tau * r / n * 0.92), W.BLUE)


def tables(w):
    for k in range(9):
        table(w, k)


def lives(w):
    for k in range(9):
        life(w, k)


def jungle(w):
    def paint(d, i, h):
        return ("wood", (A, B, W.BLUE, B)[(i // 2 + h) % 4], (i + 2 * h) % 11 == 0, 0)
    ground(w, rise, 28, paint)
    for i in range(70):
        d = dirn(2.39996 * i, math.asin(1 - 2 * (i + 0.5) / 70))
        if max(d @ c for c, _, _ in TABLES) > math.cos(0.44):
            continue
        round_tree(w, d * (rise(d) + 3), d, 1.0, (A, B)[i % 2])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    aeroplane(w)
    falls(w)
    cloth(w)
    lives(w)
    tables(w)
    jungle(w)
    core(w)
    air.fill(w, "boot", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cloud")
    land.first(w, "people", "plane", "plant", "fall", "cloud", "top", "cliff", "trunk", "leaf", "wood", "core")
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
    "whole": look(TABLES[AWAY][0] * 1070 + Y * 300, TABLES[AWAY][0] * 420, 106, Y),
    "plane": look(TABLES[AWAY][0] * (TABLES[AWAY][2] + 175) + W.tangent_pair(TABLES[AWAY][0])[1] * 235, TABLES[AWAY][0] * (TABLES[AWAY][2] + 10), 100, TABLES[AWAY][0]),
    "between": look(W.unit(TABLES[2][0] + TABLES[4][0] + TABLES[5][0]) * 640, TABLES[7][0] * 640, 110, TABLES[4][0]),
    "fall": look(W.unit(TABLES[1][0] * 0.70 + W.tangent_pair(TABLES[1][0])[1] * 0.62) * 680, TABLES[1][0] * 690, 106, TABLES[1][0]),
    "low": look(W.unit(TABLES[5][0] + TABLES[7][0] + TABLES[8][0]) * 560, TABLES[5][0] * 700, 110, W.unit(TABLES[5][0] + TABLES[7][0])),
    "far": look(-TABLES[AWAY][0] * 1070 - Y * 260, Y * 0, 106, Y),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Starbear", "cytoplasm": ("Billygoat", "clumps"), "sky": "Saguaro"}
FLORA = [
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stegosaur", "Space", 2), ("Protoceratops", "Mass", 2), ("Weta", "Charge", 4), ("Kentrosaurus", "Time", 2), ("Manis", "Mass", 4))]
HIVES = []
