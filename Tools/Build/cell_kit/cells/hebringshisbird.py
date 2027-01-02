"""A park early in the morning, with four hundred bird cages hung up on poles in the air, and everybody underneath with their heads back, listening.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hebringshisbird"
SEED = 4357
NAME = "He Sang Better at Home"
DESCRIPTION = "Everybody carries the cage in one hand, with a cloth over it, and walks here, and nobody says good morning yet. Then the cages go up on hooks, on strings, up tall poles, as high as they will go, until there are hundreds of them hanging in the air like lamps, and all at once the cloths come off. It is a competition. There are judges, and they walk about underneath with their eyes shut and a small flag. You are allowed to whistle to him but you must not wave. The best one there has ever been belonged to a man who sold bicycles, and he was offered a house for it and he said no. This morning the big one in the gold cage has not said a single thing, and a sparrow with no cage has come and sat on the rope and will not stop."
ORIGIN = {
    "maker": "a man who sells bicycles",
    "today": "four hundred cages, and the cloths coming off",
    "needs": "the big one in the gold cage to say something",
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


def rise(d):
    return R + 5 + 7 * math.sin(5 * (d @ F) + 1) * math.sin(6 * (d @ S))


def path(d):
    return abs(math.sin(2.6 * (d @ F) + 1.2 * math.sin(2 * (d @ S)))) < 0.27


def cage(w, c, d, f, K, hue, n, kind):
    """c is where it is hung from"""
    s = np.cross(d, f)
    w.part = "hook"
    stick(w, c, c - d * 13 * K, 3 * K, 3 * K, hue)
    w.part = "wire"
    r = 25.0
    for i in range(n):
        q = math.tau * i / n
        o = f * math.cos(q) + s * math.sin(q)
        w.plate(c + (o * r - d * 57) * K, o, d, (3 * K, 3 * K, 44 * K), hue)
        if kind == 0:                                             # a round top, or a pointed one
            w.plate(c + (o * r * 0.80 - d * 27) * K, W.unit(o + d * 0.6), W.unit(d - o * 0.6), (3 * K, 3 * K, 18 * K), hue)
            w.plate(c + (o * r * 0.36 - d * 16.5) * K, W.unit(d + o * 0.3), W.unit(o - d * 0.3), (3 * K, 3 * K, 17 * K), hue)
        else:
            w.plate(c + (o * r * 0.54 - d * 25) * K, W.unit(o + d), W.unit(d - o), (3 * K, 3 * K, 30 * K), hue)
    w.part = "band"
    for y in (81, 35):
        hoop(w, c - d * y * K, d, f, (r + 1.5) * K, n, 5 * K, 4 * K, (hue,), 0, 0.5)
    w.part = "tray"
    w.plate(c - d * 85 * K, d, f, (38 * K, 5 * K, 38 * K), W.BLUE if hue is not W.BLUE else C)
    w.part = "perch"
    w.plate(c - d * 66 * K, d, s, (3 * K, 3 * K, 28 * K), W.BLUE)


def bird(w, c, d, f, K, hue, singing):
    """c is between its feet"""
    s = np.cross(d, f)
    v = W.unit(d + f * 0.45)
    w.part = "bird"
    w.plate(c + v * 11 * K, W.unit(f - d * 0.45), v, (12 * K, 11 * K, 18 * K), hue)
    w.plate(c - f * 9 * K - d * 2 * K, W.unit(d + f * 0.6), W.unit(f - d * 0.8), (8 * K, 3 * K, 17 * K), hue)
    h = c + v * 24 * K + f * 1 * K
    w.plate(h, f, d, (9 * K, 9 * K, 9 * K), W.BLUE if hue is not W.BLUE else B)
    w.part = "beak"
    for g in ((-1, 1) if singing else (0,)):
        w.plate(h + (f * 8 + d * 2.6 * g + d * 1) * K, W.unit(d - f * 0.5 * g), W.unit(f + d * 0.5 * g), (4 * K, 2.6 * K, 7 * K), C)


def gold(w):
    # which has not said a single thing
    top = UP * (R + 500)
    K = 4.0
    w.part = "pole"
    for g in (-1, 1):
        for h in range(3):
            stick(w, UP * (R + 6 + 168 * h) + S * (176 - 2 * h) * g, UP * (R + 170 + 168 * h) + S * (174 - 2 * h) * g, 14, 14, B)
    stick(w, top + UP * 8 + S * 186, top + UP * 8 - S * 186, 13, 13, B)
    cage(w, top, UP, F, K, C, 14, 0)
    bird(w, top - UP * 66 * K, UP, W.unit(F + S * 0.4), 3.2, A, False)
    bird(w, top + UP * 16 + S * 90, UP, W.unit(F - S * 0.3), 1.5, W.BLUE, True)
    for k in range(16):                                           # everybody is waiting for it
        a = math.tau * k / 16 + 0.1
        o = F * math.cos(a) + S * math.sin(a)
        if abs(abs(o @ S) - 0.95) < 0.10:
            continue
        r = 132 + 38 * (k % 2)
        person(w, UP * (rise(UP) + 2) + o * r, W.unit(UP + o * 0.18), -o, (A, B, W.BLUE)[k % 3], (C, W.BLUE, B)[(k // 2) % 3], (2.7, 0.4) if k % 5 == 2 else (0.5, 0.6), 0.72)


def poles(w):
    def clear(d, x, z):
        return d @ UP > math.cos(0.46)

    def put(k, d, x, z):
        f = turned(d, UP + F * math.sin(k))
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        y = 168 + 92 * abs(math.sin(1.9 * k)) + 60 * (k % 3 == 0)
        hue = (B, C, W.BLUE, B, C, A)[k % 6]
        w.part = "pole"
        stick(w, c, c + d * y, 6, 6, C if hue is not C else B)
        v = c + d * y
        w.part = "arm_"
        stick(w, v - f * 6, v + f * 44, 5, 5, C if hue is not C else B)
        K = 0.95 + 0.25 * (k % 2)
        cage(w, v + f * 40, d, f, K, hue, 7, k % 2)
        bird(w, v + f * 40 - d * 64 * K, d, turned(d, F * math.cos(2 * k) + S * math.sin(2 * k)), 0.86 * K, (A, C, A, B)[k % 4] if hue is not A else C, True)
        if k % 2:
            u = W.unit(d - f * 0.15)
            person(w, c + f * 52 + s * 20, u, W.unit(-f + s * 0.4), (A, W.BLUE, B)[k % 3], (C, B, W.BLUE)[(k // 2) % 3], ((0.4, 0.4), (2.8, 0.5), (1.6, 1.6))[k % 3], 0.72)
        elif k % 4 == 0:                                          # one that still has its cloth on
            w.part = "cloth"
            hoop(w, c - f * 40 + d * 40, d, f, 24, 7, 60, 5, (B,), -0.12)
            w.plate(c - f * 40 + d * 73, d, f, (34, 5, 34), B)
    spread(w, 128, clear, put)


def trees(w):
    for k in range(18):
        y = 1 - 2 * (k + 0.5) / 18
        q = 2.39996 * k + 1.7
        d = W.unit(UP * y + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(1 - y * y))
        if d @ UP > 0.86:
            continue
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        w.part = "trunk"
        stick(w, c, c + d * 280 + f * 22, 15, 15, C)
        for m in range(5):
            a = 2.4 * m
            o = f * math.cos(a) + np.cross(d, f) * math.sin(a)
            p = c + d * (320 + 24 * math.sin(m)) + o * (62 if m else 0) + f * 22
            w.part = "leaf"
            hoop(w, p, d, f, 40, 8, 27, 7, (A,), 0.55)
            w.plate(p + d * 17, d, f, (34, 7, 34), A)


def park(w):
    def paint(d, i, h):
        if path(d):
            return ("way", C if (i + h) % 4 else W.BLUE, False, 0)
        return ("grass", (A if d @ W.unit(S + UP) > -0.05 else B) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    gold(w)
    poles(w)
    trees(w)
    park(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    gold(w)
    poles(w)
    trees(w)
    park(w)
    core(w)
    air.fill(w, "tree", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, 26, 6, second="leaf")
    land.first(w, "beak", "bird", "hat", "head", "arm", "man", "perch", "hook", "wire", "band", "tray", "arm_", "pole", "cloth", "trunk", "leaf", "way", "grass", "core", "core")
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
    "whole": look(F * 760 + S * 640 + UP * 840, UP * 500, 104, UP),
    "gold": look(UP * (R + 210) + F * 215 + S * 60, UP * (R + 330), 104, UP),
    "inside": look(UP * (R + 300) + F * 62 - S * 50, UP * (R + 290) - F * 60 + S * 50, 108, UP),
    "under": look(at(330, 160, 60), at(210, 40, 250), 104, axes(330, 160)[0]),
    "row": look(at(-360, 60, 230), at(-160, 10, 210), 104, axes(-360, 60)[0]),
    "far": look(-F * 900 - S * 540 + UP * 460, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Birdhouses", "membrane": "Doorwasopen", "cytoplasm": ("Birdsong", "even"), "sky": "Woodland"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "DevilsFingers", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zebra", "Space", 2), ("Quetzal", "Time", 4), ("ViolinBeetle", "Mass", 4), ("Poodle", "Charge", 4), ("Paradisaea", "Charge", 4))]
HIVES = []
