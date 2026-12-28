"""A town at the bottom of a red mountain that turned out to be made of silver.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "yououghttoseethehill"
SEED = 4376
NAME = "It Is All the Way Through"
DESCRIPTION = "Somebody lit a fire up there one cold night, and in the morning the ground had gone shiny. Now there are five thousand holes in the mountain and it is the richest town in the world. The llamas come down with it, the mules go round and round, and somebody hits every coin with a hammer. It has got a bit shorter."
ORIGIN = {
    "maker": "somebody who was cold and lit a fire",
    "today": "a red mountain with five thousand holes in it",
    "needs": "a hammer, and one more bag",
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


TALL = 372.0


def side(y):
    """how wide the hill is, that high up"""
    t = max(0.0, 1 - y / TALL)
    return 34 + 246 * t ** 1.15


def rise(d):
    return table(d, 320, 0.92)


def skin(q, y, out=0.0):
    r = side(y) * (1 + 0.06 * math.sin(3 * q + 0.01 * y) + 0.035 * math.sin(8 * q))
    o = F * math.cos(q) + S * math.sin(q)
    return UP * (BASE + y) + o * (r + out), o


def llama(w, c, u, f, hue, K=1.0):
    s = np.cross(u, f)
    w.part = "llama"
    w.plate(c + u * 31 * K, u, f, (17 * K, 17 * K, 36 * K), W.BLUE)
    w.plate(c + u * 50 * K + f * 17 * K, f, u, (9 * K, 9 * K, 29 * K), W.BLUE)
    w.plate(c + u * 65 * K + f * 22 * K, u, f, (9 * K, 9 * K, 17 * K), W.BLUE)
    for e in (-1, 1):
        w.plate(c + u * 12 * K + f * 12 * e * K, f, u, (15 * K, 5 * K, 23 * K), W.BLUE)
    w.part = "bag"
    for g in (-1, 1):
        w.plate(c + u * 35 * K + s * 13 * g * K - f * 3 * K, W.unit(s * g + u * 0.4), f, (18 * K, 8 * K, 23 * K), hue)


def path(w):
    # up one side and down the other, and it goes round five times
    n = 104
    for j in range(n):
        t = j / n
        q, y = 5 * math.tau * t, 14 + (TALL - 60) * t
        p, o = skin(q, y, 13)
        p2, _ = skin(q + 0.04, y + 0.04 * (TALL - 60) / (5 * math.tau), 13)
        f = W.unit(p2 - p)
        u = W.unit(UP - f * (UP @ f))
        w.part = "path"
        step = 5 * math.tau / n * (side(y) + 13)
        w.plate(p, u, f, (31, 8, step * 0.95), A)
        if j % 2 == 0:
            llama(w, p + u * 5, u, f if j % 4 else -f, C if j % 4 else B, 0.86)
        elif j % 6 == 1:
            person(w, p + u * 5, u, f, B, W.BLUE, (0.4, 1.3), 0.5)


def hill(w):
    rows = 12
    for h in range(rows):
        y = -46 + (TALL + 40) * (h + 0.5) / rows
        tall = (TALL + 40) / rows
        n = max(9, round(math.tau * side(max(0, y)) / 52))
        for j in range(n):
            q = math.tau * (j + 0.5 * (h % 2)) / n
            p, o = skin(q, max(0, y), -9)
            p = p + UP * min(0, y)
            t = S * math.cos(q) - F * math.sin(q)
            wide = math.tau * side(max(0, y)) / n
            if (5 * j + 7 * h) % 9 == 0 and 0 < h < rows - 2:     # there is a hole here
                w.part = "prop"
                for g in (-1, 1):
                    w.plate(p + t * wide * 0.38 * g + o * 9, o, UP, (8, 22, tall * 0.8), W.BLUE)
                w.plate(p + UP * tall * 0.40 + o * 9, UP, t, (22, 8, wide * 0.9), W.BLUE)
                person(w, p + o * 20 - UP * tall * 0.36, UP, o, A, W.BLUE, (1.2, 2.2), 0.34)
                continue
            seam = math.sin(4 * q + 0.021 * y + 1.5 * math.sin(0.02 * y)) > 0.90
            w.part = "seam" if seam else "rock"
            slope = 246 * 1.15 / TALL * max(0.0, 1 - y / TALL) ** 0.15
            w.plate(p + o * (5 if seam else 0), W.unit(o + UP * min(0.75, slope)), t, (tall * 1.10, 14, wide * 0.94), W.BLUE if seam else C)
    w.part = "cross"
    c = G(0, TALL + 6, 0)
    stick(w, c, c + UP * 74, 9, 9, W.BLUE)
    w.plate(c + UP * 52, UP, F, (9, 9, 42), W.BLUE)


def mint(w):
    # where the mules go round and the hammer comes down
    d = W.unit(UP * math.cos(0.98) + S * math.sin(0.98))
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (rise(d) + 5)
    w.part = "wheel"
    stick(w, c, c + d * 142, 17, 17, W.BLUE)
    hoop(w, c + d * 118, d, f, 84, 22, 16, 17, (B, B, W.BLUE))
    for m in range(4):
        q = math.tau * m / 4 + 0.4
        o = f * math.cos(q) + s * math.sin(q)
        w.part = "wheel"
        stick(w, c + d * 104 + o * 10, c + d * 104 + o * 78, 9, 9, B)
        w.part = "mule"
        t = s * math.cos(q) - f * math.sin(q)
        p = c + o * 92
        w.plate(p + d * 45, d, t, (24, 24, 58), W.BLUE)
        w.plate(p + d * 66 + t * 37, W.unit(t + d * 0.4), W.unit(d + t * 0.5), (16, 15, 36), W.BLUE)
        for e in (-1, 1):
            w.plate(p + d * 17 + t * 20 * e, t, d, (20, 7, 33), W.BLUE)
    for g in (-1, 1):
        p = c + s * 190 * g
        w.part = "anvil"
        w.plate(p + d * 17, d, s, (40, 34, 40), B)
        w.part = "coin"
        for m in range(5):
            w.plate(p + d * (38 + 7 * m) + f * 2 * math.sin(2 * m), d, W.unit(f + s * m), (24, 5, 24), C)
        person(w, p - f * 48, d, f, A, B, (2.8, 1.4), 1.05)
        w.part = "hammer"
        w.plate(p - f * 26 + d * 128, W.unit(f - d * 0.6), s, (22, 22, 42), W.BLUE)


def town(w):
    M = W.unit(UP * math.cos(0.98) + S * math.sin(0.98))

    def clear(d, x, z):
        return d @ UP > math.cos(0.80) or d @ M > math.cos(0.52)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.02)
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 11 == 5:                                           # a church, because you never know
            w.part = "church"
            for g in (-1, 1):
                for h in range(4):
                    hoop(w, c + s * 32 * g + d * (18 + 34 * h), d, f, 19, 4, 32, 7, (B, W.BLUE) if h % 2 else (B,))
                hoop(w, c + s * 32 * g + d * 146, d, f, 15, 6, 26, 6, (C,), tilt=0.7)
            w.plate(c + d * 50 + f * 4, f, s, (96, 8, 34), W.BLUE)
            w.part = "gate"
            hoop(w, c + d * 92 + f * 10, f, d, 11, 8, 6, 6, (A,))
            return
        home(w, d, f, (W.BLUE, B, W.BLUE)[k % 3], (B, C, B)[k % 3], 0.9, 1 + k % 2, A)
    spread(w, 150, clear, put)


def plain(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.44:
            return None
        return ("land", (A if d @ S > -0.25 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    path(w)
    hill(w)
    mint(w)
    town(w)
    plain(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    path(w)
    hill(w)
    mint(w)
    town(w)
    plain(w)
    core(w)
    air.fill(w, "leaf", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="camel")
    land.first(w, "hat", "head", "arm", "man", "bag", "llama", "coin", "hammer", "anvil", "mule", "wheel", "cross", "prop", "path", "seam", "rock", "gate", "church", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 760 + S * 860 + UP * 960, UP * 600, 104, UP),
    "path": look(G(250, 130, 230), G(60, 150, 60), 104, UP),
    "top": look(G(70, 500, 150), G(0, 330, -10), 104, UP),
    "mint": look(W.unit(UP * math.cos(1.25) + S * math.sin(1.25) - F * 0.55) * (R + 260), W.unit(UP * math.cos(0.98) + S * math.sin(0.98)) * (R + 100), 104, UP),
    "street": look(W.unit(UP * 0.35 + F * 0.95) * (R + 190), G(0, 160, 0), 104, UP),
    "far": look(-F * 860 - S * 640 + UP * 640, UP * 500, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Hydrodam", "cytoplasm": ("Highpasture", "even"), "sky": "Longwaydown"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Bison", "Space", 2), ("Hedgehog", "Mass", 2), ("Stag", "Time", 2), ("Wolf", "Charge", 2))]
HIVES = []
