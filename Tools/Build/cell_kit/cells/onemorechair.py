"""Somebody standing on one hand, on top of forty chairs, on top of a table, on top of four bottles, in a round theatre with a gold roof.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onemorechair"
SEED = 4356
NAME = "Pass Me Another Chair"
DESCRIPTION = "It began with four bottles, and a table on top of the bottles, and one chair on the table, and he sat on it and everybody clapped, and it could have stopped there. But he put his hand out. So they threw him another one. He has got forty now, one on top of another, all leaning a different way, and he is standing on one hand on the back of the last one with his feet against a painted cloud. The band has stopped, except for one drum. There is somebody holding the table. She has held it every night for nineteen years, and she has never once looked up. The next chair is already in the air. Nobody has worked out how he gets down, and he never tells them, because they always clap too soon and go home."
ORIGIN = {
    "maker": "somebody who was told to sit down",
    "today": "four bottles, a table and a great many chairs",
    "needs": "nobody to sneeze until he has come down",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


HALL = 236.0


def rise(d):
    return table(d, 268, 1.0)


def chair(w, c, u, f, K, hue):
    """c is under its feet"""
    s = np.cross(u, f)
    w.part = "seat"
    w.plate(c + u * 24 * K, u, f, (26 * K, 4 * K, 26 * K), hue)
    w.plate(c + (u * 46 - f * 12) * K, W.unit(f + u * 0.12), s, (13 * K, 4 * K, 25 * K), hue)
    w.part = "chairleg"
    for i in (-1, 1):
        for j in (-1, 1):
            h = 22 if i > 0 else 40
            w.plate(c + (f * 11 * i + s * 11 * j + u * h / 2) * K, f, u, (3.6 * K, 3.6 * K, (h if i > 0 else 20) * K), hue)
        w.plate(c + (s * 11 * i - f * 12 + u * 33) * K, f, u, (3.6 * K, 3.6 * K, 13 * K), hue)


def tower(w):
    w.part = "bottle"
    for i in (-1, 1):
        for j in (-1, 1):
            hoop(w, G(24 * i, 24, 17 * j), UP, F, 5, 5, 22, 4, (A,))
            stick(w, G(24 * i, 35, 17 * j), G(24 * i, 45, 17 * j), 4, 4, A)
    w.part = "table"
    w.plate(G(0, 48, 0), UP, F, (62, 5, 82), W.BLUE)
    for i in (-1, 1):
        for j in (-1, 1):
            stick(w, G(33 * i, 51, 24 * j), G(33 * i, 79, 24 * j), 5, 5, W.BLUE)
    w.plate(G(0, 82, 0), UP, F, (62, 5, 82), C)
    p, a = G(0, 85, 0), 0.0
    for k in range(17):
        lean = W.unit(UP + F * 0.10 * math.sin(1.9 * k) + S * 0.10 * math.cos(2.6 * k))
        a += 1.75
        f = W.unit(np.cross(np.cross(lean, F * math.cos(a) + S * math.sin(a)), lean))
        chair(w, p, lean, f, 0.92, (C, C, B)[k % 3])
        p = p + lean * 26.5 * 0.92 + (f * 1.5 if k % 2 else -f * 1.5)
    # and him, on one hand
    v = W.unit(UP + S * 0.06)
    w.part = "arm"
    w.plate(p + v * 20, F, v, (8, 8, 34), W.BLUE)
    w.plate(p + v * 50 - S * 33, F, W.unit(S + v * 0.2), (8, 8, 40), W.BLUE)
    w.part = "head"
    w.plate(p + v * 24 - S * 15, F, v, (15, 15, 17), W.BLUE)
    w.part = "man"
    w.plate(p + v * 58, F, v, (26, 15, 38), A)
    for g in (-1, 1):
        o = W.unit(v + S * 0.42 * g)
        w.plate(p + v * 82 + o * 26 + S * 6 * g, F, o, (11, 11, 46), A)
    q = G(70, 300, 40)                                            # the next one is already in the air
    chair(w, q, W.unit(UP + F * 0.7 + S * 0.3), W.unit(F - UP * 0.7), 0.92, C)
    person(w, G(74, 4, 56), UP, W.unit(-F - S * 0.6), B, C, (2.7, 2.6), 0.62)
    person(w, G(-62, 4, 0), UP, F, A, W.BLUE, (1.4, 1.4), 0.66)   # who has never once looked up
    for k in range(9):                                            # the band, except for one drum
        a = 2.2 + 0.23 * k
        o = F * math.cos(a) + S * math.sin(a)
        person(w, G(0, 4, 0) + o * 158, UP, -o, B, W.BLUE, (0.5, 0.5) if k != 4 else (1.6, 1.2), 0.5)
        w.part = "drum"
        if k == 4:
            hoop(w, G(0, 16, 0) + o * 132, UP, F, 17, 8, 22, 5, (C, W.BLUE))
        elif k % 2:
            w.plate(G(0, 14, 0) + o * 138, UP, o, (13, 20, 13), C)


def hall(w):
    # red boxes, four floors of them, and a gold roof
    n = 26
    for h in range(4):
        y = 20 + 84 * h
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            o = F * math.cos(a) + S * math.sin(a)
            t = np.cross(UP, o)
            if h < 2 and k in (0, n - 1):
                continue                                          # the way in
            wide = math.tau * HALL / n
            c = UP * (BASE + y) + o * HALL
            w.part = "box"
            w.plate(c + UP * 3, UP, t, (54, 6, wide * 0.94), C)
            w.plate(c - o * 28 + UP * 16, W.unit(o - UP * 0.2), t, (24, 6, wide * 0.80), C if (k + h) % 2 else B)
            w.part = "post"
            stick(w, c + t * wide / 2 - o * 26 + UP * 2, c + t * wide / 2 - o * 26 + UP * 82, 6, 6, W.BLUE)
            w.part = "wall"
            w.plate(c + o * 27 + UP * 42, o, t, (72, 6, math.tau * (HALL + 27) / n * 0.95), B)
            w.part = "crowd"
            for g in (-1, 1):
                if (3 * k + 5 * h + g) % 7:
                    e = c + t * 13 * g - o * 8 + UP * 24
                    w.plate(e, o, UP, (15, 11, 22), (A, W.BLUE, B)[(k + h + g) % 3])
                    w.plate(e + UP * 19 - o * 2, W.unit(o - UP * 0.5), UP, (10, 10, 11), W.BLUE)
    for m in range(4):                                            # the roof, with clouds painted on it
        q = 0.16 + 0.27 * m
        r, y = (HALL + 26) * math.cos(q), 352 + 176 * math.sin(q)
        k = max(8, int(28 * math.cos(q)))
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "roof"
            w.plate(UP * (BASE + y) + o * r, W.unit(o * math.cos(q) * 0.7 + UP * math.sin(q)), np.cross(UP, o), (58, 7, math.tau * r / k * 0.9), C if (i + m) % 3 else A)


def seats(w):
    # the cheap ones, which go all the way round the back
    for i in range(13):
        t = 0.98 + 0.158 * i
        m = max(1, int(math.tau * R * math.sin(t) / 62))
        for j in range(m):
            if j % 9 == 0:
                continue
            q = math.tau * j / m
            d = W.unit(UP * math.cos(t) + (F * math.cos(q) + S * math.sin(q)) * math.sin(t))
            c = d * (rise(d) + 3)
            f = turned(d, UP)
            s = np.cross(d, f)
            hue = (B, C, B)[(j // 3 + i) % 3]
            w.part = "stall"
            w.plate(c + d * 12, d, f, (42, 7, 32), hue)
            w.plate(c + d * 27 - f * 16, W.unit(f + d * 0.2), s, (36, 6, 42), hue)
            if (7 * j + 3 * i) % 5 < 2:
                w.part = "crowd"
                w.plate(c + d * 29, f, d, (20, 14, 25), (A, W.BLUE)[j % 2])
                w.plate(c + d * 50, W.unit(f - d * 0.4), d, (13, 13, 13), W.BLUE)


def carpet(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.32:
            return ("ring", A if (i + h) % 5 else W.BLUE, False, 0)
        return ("land", (A if h % 4 < 2 else B) if t < 0.95 else (C if (i + h) % 2 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    tower(w)
    hall(w)
    seats(w)
    carpet(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tower(w)
    hall(w)
    seats(w)
    carpet(w)
    core(w)
    air.fill(w, "chair", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="star")
    land.first(w, "hat", "head", "arm", "man", "bottle", "drum", "chairleg", "seat", "table", "post", "crowd", "box", "wall", "roof", "stall", "ring", "land", "core", "core")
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
    "whole": look(F * 960 + S * 420 + UP * 720, UP * 560, 104, UP),
    "up": look(G(66, 26, -60), G(0, 380, 0), 104, F),
    "him": look(G(124, 420, 96), G(0, 490, 0), 104, UP),
    "boxes": look(G(-190, 210, 40), G(40, 190, 0), 104, UP),
    "down": look(G(60, 510, -60), G(0, 60, 0), 104, F),
    "far": look(-F * 900 - S * 560 + UP * 380, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Chairs", "membrane": "Stringsattached", "cytoplasm": ("Matinee", "clumps"), "sky": "Backbackhesaid"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.1},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Toucan", "Time", 4), ("Hornet", "Space", 4), ("Centrocercus", "Charge", 4), ("Velociraptor", "Mass", 2), ("Lyrebird", "Charge", 4))]
HIVES = []
