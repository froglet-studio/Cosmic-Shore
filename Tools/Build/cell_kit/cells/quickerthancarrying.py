"""Logs sliding down a long wooden water chute on tall trestles, out of the mountains and down to a lake.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "quickerthancarrying"
SEED = 4086
NAME = "It Is Quicker Than Carrying It"
DESCRIPTION = "A wooden trough full of water that goes nearly twice round on tall legs, with whole trees coming down it. Somebody is riding on one of them, standing up."
ORIGIN = {
    "maker": "a wood at the top and a lake at the bottom",
    "today": "planks, more planks, and the water that was going that way",
    "needs": "somebody who was told to get off",
}
G0 = 456.0
H = W.frame([0.22, 0.93, 0.30], [0.89, 0.03, -0.46])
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


UP = Y                                                            # the wood is at the top. The lake is underneath
S1, S2 = X, Z
R = 470.0
Q0, Q1 = 0.55, 2.42
TURNS = 1.9


def around(b):
    return S1 * math.cos(b) + S2 * math.sin(b)


def at(a, b, r=1.0):
    return (UP * math.cos(a) + around(b) * math.sin(a)) * r


def hill(d):
    """The mountain at the top, and valleys that they did not feel like going down into."""
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    b = math.atan2(d @ S2, d @ S1)
    z = R + 150 * max(0.0, 1 - a / 0.55) ** 1.1 + 34 * math.sin(3 * b + 2.2 * a) * min(1.0, a / 0.6)
    if a > 2.42:
        return R - 26
    return z


def flume(q):
    """q goes from 0 to 1, top to bottom, and it never once goes up."""
    a = Q0 + (Q1 - Q0) * q ** 0.94
    b = math.tau * TURNS * q + 0.10 * math.sin(9 * q)
    return at(a, b) * (836 - 330 * q ** 1.15)


def way(q):
    p = flume(q)
    f = W.unit(flume(min(1.0, q + 0.003)) - flume(max(0.0, q - 0.003)))
    u = W.unit(W.unit(p) - f * (W.unit(p) @ f))
    return p, u, f, np.cross(u, f)


N = 150


def trough(w):
    for i in range(N):
        q = (i + 0.5) / N
        p, u, f, s = way(q)
        L = np.linalg.norm(flume((i + 1) / N) - flume(i / N))
        w.part = "water"
        w.plate(p + u * 2, u, f, (42, 7, L * 0.99), A if i % 5 else W.BLUE)
        for m in (-1, 1):
            for h in range(2):
                w.part = "side"
                w.plate(p + s * m * (31 + 15 * h) + u * (9 + 19 * h), W.unit(s * m - u * 0.8), f, (22, 6, L * 0.98), C if (i // 2 + h) % 4 else W.BLUE)
        if i % 4 == 0:                                            # a plank to walk on, if you are not frightened of anything
            w.part = "walk"
            w.plate(p + s * 72 + u * 30, u, f, (22, 6, 4 * L * 0.94), W.BLUE)


def legs(w):
    for i in range(0, N, 5):
        q = (i + 0.5) / N
        p, u, f, s = way(q)
        d = W.unit(p)
        s = W.unit(s - d * (s @ d))
        foot = hill(d) - 4
        H = np.linalg.norm(p) - 8 - foot
        n = max(1, round(H / 62))
        P = {}
        for m in (-1, 1):
            for h in range(n + 1):
                z = h / n
                P[m, h] = d * (foot + H * z) + s * m * (24 + 0.24 * H * (1 - z))
        for h in range(n):
            for m in (-1, 1):
                v = P[m, h + 1] - P[m, h]
                w.part = "leg"
                w.plate((P[m, h] + P[m, h + 1]) / 2, W.unit(np.cross(v, np.cross(d, s))), W.unit(v), (12, 12, np.linalg.norm(v) * 0.95), B if h % 2 else W.BLUE)
            if h:
                v = P[1, h] - P[-1, h]
                w.part = "brace"
                w.plate((P[1, h] + P[-1, h]) / 2, d, W.unit(v), (8, 8, np.linalg.norm(v) * 0.9), W.BLUE)
            v = P[1 if h % 2 else -1, h + 1] - P[-1 if h % 2 else 1, h]
            w.part = "brace"
            w.plate((P[1 if h % 2 else -1, h + 1] + P[-1 if h % 2 else 1, h]) / 2 + np.cross(d, s) * 9, np.cross(d, s), W.unit(v), (8, 6, np.linalg.norm(v) * 0.88), C)


def log(w, c, u, f, L, r, on=0, k=0):
    s = np.cross(u, f)
    n = max(2, round(L / 42))
    for i in range(n):
        for j in range(6):
            g = math.tau * (j + 0.5) / 6
            o = s * math.cos(g) + u * math.sin(g)
            w.part = "log"
            w.plate(c + f * L * ((i + 0.5) / n - 0.5) + o * r, o, f, (r * 0.95, 6, L / n * 0.95), B if (i + j) % 3 else W.BLUE)
    for m in (-1, 1):
        w.part = "end"
        w.plate(c + f * m * (L / 2 + 2), f, u, (r * 1.5, 5, r * 1.5), C)
    if on:
        w.part = "person"
        person(w, c + u * (r + 4), u, f, C, A, (1.5, 1.8), 0.72)
        w.part = "pole"
        w.plate(c + u * (r + 48), f, W.unit(s + u * 0.12), (5, 5, 168), W.BLUE)


def logs(w):
    for k in range(17):
        q = 0.035 + 0.056 * k + 0.010 * math.sin(3 * k)
        p, u, f, s = way(q)
        log(w, p + u * 24, u, f, 112 + 34 * math.sin(2 * k), 16 + 3 * math.sin(5 * k), on=1 if k in (4, 9) else 0, k=k)
        if k in (4, 9, 13):                                       # it does splash
            for j in range(16):
                g = 2.399963 * j
                v = W.unit(-f * 0.4 + u * (0.7 + 0.4 * math.sin(j)) + s * math.cos(g))
                w.part = "splash"
                w.plate(p + u * 30 + f * (64 - 5 * j) + v * (30 + 3.0 * j), np.cross(v, f), v, (9, 7, 22), W.BLUE if j % 3 else A)


def top(w):
    for k in range(60):                                           # firs, and quite a lot of places where there was one
        g = 2.399963 * k
        a = 0.10 + 1.62 * math.sqrt((k + 0.5) / 60)
        d = at(a, g)
        e = hill(d)
        near = min(np.linalg.norm(flume(j / 60) - d * (e + 90)) for j in range(61))
        f = turned(d, UP + S1 * 0.01)
        s = np.cross(d, f)
        c = d * (e - 4)
        if near < 92 or k % 4 == 3:
            w.part = "stump"
            w.plate(c + d * 13, d, f, (24, 24, 24), B)
            w.plate(c + d * 27, d, f, (23, 5, 23), C)
            continue
        w.part = "fir"
        for h in range(4):
            for j in range(5):
                t = math.tau * (j + 0.5 * (h % 2)) / 5
                o = f * math.cos(t) + s * math.sin(t)
                r = 27 - 6 * h
                w.plate(c + d * (34 + 27 * h) + o * r, W.unit(o + d * 0.7), W.unit(d - o * 0.7), (1.15 * r + 4, 6, 40 - 3 * h), A if (h + k) % 3 else W.BLUE)
    p, u, f, s = way(0.0)                                         # where they put them in
    d = W.unit(p)
    w.part = "stage"
    for i in range(5):
        w.plate(p - f * (26 + 34 * i) - u * 4, u, f, (150, 9, 31), W.BLUE if i % 2 else C)
    for k in range(4):
        w.part = "person"
        person(w, p - f * (40 + 32 * k) + s * (58 if k % 2 else -58) + u * 2, u, W.unit(f * 0.5 - s * (1 if k % 2 else -1)), (A, C, B)[k % 3], (C, B, A)[k % 3], (1.3, 1.3), 0.66)
    log(w, p - f * 104 + u * 18, u, f, 122, 16)


def lake(w):
    for k in range(56):                                           # all the ones that have got here
        g = 2.399963 * k
        a = math.pi - 0.60 * math.sqrt((k + 0.5) / 56)
        d = at(a, g)
        f = turned(d, around(g + 1.4 + 0.5 * math.sin(k)))
        log(w, d * (R - 10), d, f, 84, 12)
    for k in range(4):                                            # they walk about on them, and hardly ever fall in
        d = at(math.pi - 0.16 - 0.13 * k, 1.7 * k)
        f = turned(d, around(1.7 * k))
        w.part = "person"
        person(w, d * (R + 5), d, f, (C, A)[k % 2], B, (1.6, 1.6), 0.72)
        w.part = "pole"
        w.plate(d * (R + 50) + np.cross(d, f) * 34, f, W.unit(d + f * 0.3), (5, 5, 128), W.BLUE)

    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP)))
        if a > 2.42:
            return ("lake", A if h % 3 else W.BLUE, False, 0)
        z = hill(d) - R
        if z > 96:
            return ("ground", W.BLUE, False, 0)
        return ("ground", B if z < -8 else (W.BLUE if z < 18 else C if h % 5 == 0 else W.BLUE), (i + 2 * h) % 4 == 0, 0)
    ground(w, hill, 44, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    logs(w)
    trough(w)
    legs(w)
    top(w)
    lake(w)
    core(w)
    air.fill(w, "tree", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="post")
    land.first(w, "person", "pole", "splash", "end", "log", "water", "side", "walk", "brace", "leg", "stage", "stump", "fir", "lake", "ground", "core")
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
    "whole": look(at(1.05, 0.2, 1160), at(0.6, 0.2, 420), 104, UP),
    "ride": look(way(0.10)[0] + way(0.10)[1] * 58, way(0.17)[0] + way(0.17)[1] * 26, 104, way(0.12)[1]),
    "rider": look(way(0.315)[0] + way(0.315)[1] * 74 + way(0.315)[3] * 60, way(0.262)[0] + way(0.262)[1] * 50, 104, way(0.29)[1]),
    "under": look(W.unit(way(0.38)[0]) * (hill(W.unit(way(0.38)[0])) + 70), way(0.46)[0] * 0.93, 104, way(0.42)[1]),
    "top": look(way(0.0)[0] - way(0.0)[2] * 250 + way(0.0)[1] * 110, way(0.07)[0], 104, way(0.0)[1]),
    "lake": look(at(2.30, 0.5, 860), at(2.95, 0.5, 480), 104, -UP),
}
PARTS = {"nucleus": "Luggage", "membrane": "Masonry", "cytoplasm": ("Billygoat", "streams"), "sky": "Hehasgotone"}
FLORA = [
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Maize", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Symphysodon", "Space", 4), ("Gharial", "Time", 2), ("Triops", "Charge", 4), ("Sunbittern", "Mass", 4), ("Mayfly", "Charge", 5))]
HIVES = []
