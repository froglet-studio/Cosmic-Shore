"""A graveyard at night, all candles and orange flowers, with everybody's family having supper on the graves.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "setaplace"
SEED = 4158
NAME = "Set a Place for Grandad"
DESCRIPTION = "He comes once a year, and he likes it if there is something to eat. So they have brought his supper, and his hat, and a glass of what he always had, and put it all out on top of him, with about two hundred candles. They have laid a path of orange petals from the gate so that he can find the way. Everybody else's grandad is coming too, so it is quite full. There is a band. Nobody is sad, or not only. Come in along the petals and go round between the tables, and mind the bread."
ORIGIN = {
    "maker": "a hill with a wall round it, where everybody's grandad is",
    "today": "two hundred candles, a great many oranges, and his hat",
    "needs": "somebody to start the music again",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.02, 0.39])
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


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def way(t):
    """from the gate, round and round, up to him"""
    return spot(0.4 + 5.6 * t ** 0.8, 0.30 + 1.62 * t)


def candle(w, p, u, h):
    f = turned(u, F if abs(u @ F) < 0.9 else S)
    w.part = "candle"
    w.plate(p + u * h / 2, f, u, (8, 8, h), W.BLUE)
    w.part = "flame"
    w.plate(p + u * (h + 10), f, u, (7, 7, 15), A)


def grave(w, d, f, k, big=1.0):
    """he is in there. This is all his"""
    s = np.cross(d, f)
    c = d * (R + 2)
    K = big
    w.part = "slab"
    for i in range(3):
        w.plate(c + d * 10 * K + f * (i - 1) * 40 * K, d, f, (56 * K, 17 * K, 38 * K), W.BLUE)
    w.part = "stone"
    w.plate(c - f * 70 * K + d * 38 * K, f, d, (50 * K, 12 * K, 66 * K), B if k % 3 else A)
    if k % 2:
        w.plate(c - f * 70 * K + d * 90 * K, f, d, (12 * K, 10 * K, 34 * K), W.BLUE)
        w.plate(c - f * 70 * K + d * 96 * K, f, s, (10 * K, 8 * K, 32 * K), W.BLUE)
    else:
        w.plate(c - f * 70 * K + d * 78 * K, f, s, (14 * K, 12 * K, 34 * K), W.BLUE)
    w.part = "flower"                                             # orange, because they can see that colour
    for i in range(6):
        for m in (-1, 1):
            w.plate(c + f * (i - 2.5) * 23 * K + s * m * 36 * K + d * 11 * K, W.unit(d + s * m * 0.5), W.unit(f + s * 0.4 * (-1) ** i), (15 * K, 11 * K, 19 * K), C)
    w.part = "supper"
    for i in range(3):
        w.plate(c + f * (i - 1) * 30 * K + s * 8 * (-1) ** i * K + d * 24 * K, d, f, (19 * K, 8 * K, 19 * K), (A, C, B)[(i + k) % 3])
    for i in range(2):
        candle(w, c + f * 46 * (2 * i - 1) * K + s * 17 * (-1) ** (i + k) * K + d * 20 * K, d, (24 + 7 * ((i + k) % 3)) * K)


def families(w):
    DONE.clear()
    n = 21
    for i in range(n):
        t = (i + 0.6) / n
        d = way(t)
        v = turned(d, way(t + 0.01) - d)
        s = np.cross(d, v)
        for m in (-1, 1):
            e = W.unit(d + s * m * 0.225)
            if any(e @ q > math.cos(0.27) for q in DONE):
                continue
            DONE.append(e)
            k = len(DONE)
            f = turned(e, d * m if False else -s * m)
            g = np.cross(e, f)
            grave(w, e, f, k)
            for j in range(3):                                    # everybody sits round him
                o = (g, -g, W.unit(g * 0.2 + f))[j]
                q = W.unit(e * R + o * 68 + f * (10 if j < 2 else 26))
                w.part = "family"
                person(w, q * (R + 3), q, turned(q, e - q), (A, W.BLUE, B, C)[(k + j) % 4], (C, A, W.BLUE, B)[(k * 2 + j) % 4], ((1.4, 0.6), (0.6, 2.6), (0.6, 0.6))[(k + j) % 3], 0.66 if j else 0.80)


def petals(w):
    n = 104
    for i in range(n):
        t = (i + 0.5) / n
        d = way(t)
        v = turned(d, way(t + 0.004) - d)
        s = np.cross(d, v)
        L = np.linalg.norm(way(t + 0.5 / n) - way(t - 0.5 / n)) * R
        w.part = "petals"
        for j in range(2):
            w.plate(W.unit(d * R + s * (j - 0.5) * 33) * (R + 4), d, v, (30, 7, L * 0.93), C)
        if i % 4 == 2:
            for m in (-1, 1):
                candle(w, W.unit(d * R + s * m * 45) * (R + 3), d, 27)
    for i in range(7):                                            # paper flags. They have skeletons on them, dancing
        t = 0.08 + 0.135 * i
        d = way(t)
        v = turned(d, way(t + 0.004) - d)
        s = np.cross(d, v)
        for m in (-1, 1):
            for h in range(5):
                w.part = "arch"
                g = h * 0.40
                w.plate(d * (R + 14 + 150 * math.sin(g + 0.12)) + s * m * 92 * math.cos(g), W.unit(d * math.sin(g) + s * m * math.cos(g)), W.unit(d * math.cos(g) - s * m * math.sin(g) * 0.7), (17, 14, 52), C if h % 2 else B)
        for j in range(7):
            w.part = "paper"
            w.plate(d * (R + 118 - 4 * (3 - abs(j - 3))) + s * (j - 3) * 19, v, d, (16, 3, 27), (A, W.BLUE, B)[(i + j) % 3])


def grandad(w):
    """seven steps, and his picture on the top one"""
    d0 = UP * (R + 2)
    for h in range(6):
        r = 112 - 17 * h
        m = max(5, round(math.tau * r / 44))
        for j in range(m):
            g = math.tau * (j + 0.5 * h) / m
            o = F * math.cos(g) + S * math.sin(g)
            t = W.unit(np.cross(UP, o))
            w.part = "step"
            w.plate(d0 + UP * (17 + 34 * h) + o * r, o, t, (32, 14, math.tau * r / m * 0.92), (B, W.BLUE)[h % 2])
            w.part = "flower"
            w.plate(d0 + UP * (37 + 34 * h) + o * (r - 3), W.unit(UP + o * 0.4), t, (15, 9, math.tau * r / m * 0.7), C)
            if j % 2 == h % 2 and h < 5:
                candle(w, d0 + UP * (36 + 34 * h) + o * (r - 15), UP, 25)
    t = d0 + UP * 212
    w.part = "picture"
    for m in (-1, 1):
        w.plate(t + S * m * 40 + UP * 50, F, UP, (10, 12, 100), C)
        w.plate(t + UP * (50 + 50 * m), F, S, (10, 12, 92), C)
    w.plate(t + UP * 50 - F * 6, F, UP, (70, 5, 90), W.BLUE)
    w.part = "hat"
    for e in (-1, 1):
        w.plate(t + UP * 45 + F * e * 5 - F * 6, F, UP, (34, 8, 42), A)
        w.plate(t + UP * 72 + F * e * 9 - F * 6, F, S, (9, 9, 60), B)
        w.plate(t + UP * 84 + F * e * 7 - F * 6, F, S, (18, 8, 34), B)
        w.plate(t + UP * 37 + F * e * 10 - F * 6, F, S, (7, 6, 27), W.BLUE)


def band(w):
    for k in range(5):
        a = 2.6 + 0.30 * k
        d = spot(a, 0.46)
        if any(d @ q > math.cos(0.11) for q in DONE):
            continue
        f = turned(d, UP)
        w.part = "family"
        person(w, d * (R + 4), d, f, B, C, (1.4, 1.1), 0.84)
        w.part = "guitar"
        s = np.cross(d, f)
        c = d * (R + 54) + f * 21
        w.plate(c - s * 11, f, W.unit(s + d * 0.4), (27, 10, 25), C)
        w.plate(c + s * 9 + d * 8, f, W.unit(s + d * 0.4), (20, 10, 17), C)
        w.plate(c + s * 34 + d * 18, f, W.unit(s + d * 0.4), (6, 6, 34), W.BLUE)


def hill(w):
    SEEN.clear()
    SEEN.extend(DONE)
    for i in range(60):
        SEEN.append(way(i / 60))
    for k in range(280):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.86 or any(d @ q > math.cos(0.20) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        if n % 3 == 0:
            for h in range(5):                                    # a cypress
                r = 23 - 3.4 * h
                for j in range(4):
                    g = math.tau * (j + 0.5 * h) / 4
                    o = f * math.cos(g) + np.cross(d, f) * math.sin(g)
                    w.part = "cypress"
                    w.plate(d * (R + 26 + 42 * h) + o * r * 0.7, W.unit(o + d * 0.15), d, (r * 1.3, 6, 44), B)
        else:
            grave(w, d, f, n, 0.72)

    def paint(d, i, h):
        return ("ground", (B, W.BLUE, B, A)[(i // 2 + h) % 4], d @ UP < -0.2 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


DONE, SEEN = [], []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    grandad(w)
    families(w)
    petals(w)
    band(w)
    hill(w)
    core(w)
    air.fill(w, "flower", "washing", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="candle")
    land.first(w, "flame", "candle", "hat", "picture", "supper", "guitar", "stone", "flower", "slab", "step", "paper", "arch", "family", "petals", "cypress", "ground", "core")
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
    "whole": look(F * 620 - S * 640 + UP * 880, UP * 520, 104, UP),
    "picture": look(UP * (R + 330) + F * 330 + S * 60, UP * (R + 215), 104, UP),
    "petals": look(way(0.485) * (R + 78), way(0.385) * (R + 60), 104, way(0.45)),
    "arch": look(way(0.27) * (R + 80), way(0.17) * (R + 72), 104, way(0.22)),
    "supper": look(way(0.72) * (R + 120), way(0.64) * (R + 24), 104, way(0.68)),
    "far": look(F * -880 + S * 560 - UP * 120, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Candles", "membrane": "Insidethefridge", "cytoplasm": ("Vespers", "streams"), "sky": "Steeples"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Mass", 4), ("Helix", "Space", 4), ("Grasshopper", "Time", 3), ("Micromys", "Charge", 4), ("SwordBill", "Space", 4))]
HIVES = []
