"""A village of round huts built out of the bones and tusks of mammoths, in the snow, with a fire in every one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "madeofmammoth"
SEED = 4361
NAME = "That Is Aunt's House, It Was a Big One"
DESCRIPTION = "There are no trees. There has not been a tree for four hundred miles. But there are a great many very large bones lying about, and they are dry, and they are free. So you put the jaws down first, in a ring, each one with its chin in the next one, like a stack of chairs, ninety-five of them. Then the leg bones go up for a wall, and the tusks go over the top and meet, and make a door that nobody has ever forgotten to be impressed by, and then you put the skins on and it stops being windy. It took four families a whole summer. One skull by the door has been painted with red spots, and somebody sits on it, and hits a hip bone with a hammer, and it is quite a good tune. The mammoths have come past to have a look. They did not stay."
ORIGIN = {
    "maker": "four families and one whole summer",
    "today": "ninety five jaws, each with its chin in the next one",
    "needs": "a few more to come past and fall over",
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
    return R + 6 + 12 * math.sin(6 * (d @ F) + 0.6) * math.sin(5 * (d @ S) + 1.1)


def hut(w, c, d, f, K, big):
    """a ring of jaws, a wall of legs, tusks to go over the top, and then the skins"""
    s = np.cross(d, f)
    n = 14 if big else 9
    r = 66.0
    w.part = "fire"
    for i in range(5):
        a = math.tau * i / 5
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(c + (o * 9 + d * 14) * K, W.unit(o + d * 0.5), W.unit(d - o * 0.5), (7 * K, 4 * K, 24 * K), C)
    w.part = "tusk"                                               # the door that nobody forgets to be impressed by
    for g in (-1, 1):
        p = c + (f * (r + 9) + s * 27 * g) * K
        for h in range(4):
            q0, q1 = 0.42 * h, 0.42 * (h + 0.94)
            a = p + (d * 84 * math.sin(q0) - s * g * 24 * (1 - math.cos(q0))) * K
            b = p + (d * 84 * math.sin(q1) - s * g * 24 * (1 - math.cos(q1))) * K
            stick(w, a, b, (9 - 1.2 * h) * K, (9 - 1.2 * h) * K, C)
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        o = f * math.cos(a) + s * math.sin(a)
        t = np.cross(d, o)
        if o @ f > math.cos(0.44):
            continue
        w.part = "jaw"
        for h in range(3):
            for g in (-1, 1):
                w.plate(c + (o * r + t * g * 0.24 * math.tau * r / n + d * (8 + 15 * h)) * K, o, W.unit(t * g + d * 0.75), (7 * K, 9 * K, 0.52 * math.tau * r / n * K), W.BLUE)
        w.part = "bone"
        w.plate(c + (o * (r - 3) + d * 66) * K, o, d, (11 * K, 9 * K, 34 * K), W.BLUE)
        for g in (-1, 1):
            w.plate(c + (o * (r - 3) + d * (66 + 21 * g)) * K, o, t, (8 * K, 12 * K, 20 * K), W.BLUE)
    w.part = "skin"
    for h in range(3):
        q = 0.30 + 0.42 * h
        m = (n, n - 2, max(5, n - 6))[h]
        for i in range(m):
            a = math.tau * (i + 0.5) / m
            o = f * math.cos(a) + s * math.sin(a)
            rr = 66 * math.cos(q)
            w.plate(c + (o * rr + d * (84 + 46 * math.sin(q))) * K, W.unit(o * math.cos(q) + d * 1.25 * math.sin(q)), np.cross(d, o), (29 * K, 5 * K, math.tau * rr / m * 0.93 * K), B if (i + h) % 3 else C)
    if big:
        w.part = "tusk"
        for i in range(7):
            a = math.tau * i / 7
            o = f * math.cos(a) + s * math.sin(a)
            stick(w, c + (o * 17 + d * 134) * K, c + (o * 34 + d * 172) * K, 6 * K, 6 * K, C)


def village(w):
    hut(w, UP * (rise(UP) + 2), UP, W.unit(F + S * 0.3), 2.0, True)
    f = W.unit(F + S * 0.3)
    s = np.cross(UP, f)
    c = UP * (R + 4) + f * 236 + s * 70                           # and it is quite a good tune
    w.part = "bone"
    hoop(w, c + UP * 20, UP, f, 22, 8, 32, 7, (W.BLUE,), 0.2)
    w.plate(c + UP * 39, UP, f, (36, 6, 36), W.BLUE)
    w.part = "spot"
    for k in range(5):
        a = math.tau * k / 5
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(c + UP * 20 + o * 27, o, UP, (10, 3, 10), C)
    person(w, c + UP * 43, UP, W.unit(-s + f * 0.3), A, C, (2.4, 1.2), 0.74)
    for k in range(9):
        a = -1.2 + 2.9 * k / 8
        o = f * math.cos(a) + s * math.sin(a)
        p = UP * (R + 6) + o * (212 + 24 * (k % 2)) - s * 40
        person(w, p, UP, W.unit(c - p - UP * ((c - p) @ UP)), (A, B, C)[k % 3], (B, C, A)[k % 3], (2.6, 2.6) if k % 3 == 0 else (0.5, 1.4), 0.68)

    def clear(d, x, z):
        return d @ UP > math.cos(0.68) or abs(track(d)) < 0.21

    def put(k, d, x, z):
        g = turned(d, UP + F * math.sin(2 * k) + S * math.cos(3 * k))
        c = d * (rise(d) + 2)
        if k % 5 < 3:
            hut(w, c, d, g, 0.98 + 0.2 * (k % 3) / 2, False)
            person(w, c + g * 104 + np.cross(d, g) * 24, d, -g if k % 2 else g, (A, B, C)[k % 3], (C, A, B)[k % 3], (0.4, 1.8), 0.62)
        else:                                                     # they are lying about, and they are free
            for m in range(7):
                a = 2.4 * m + k
                o = g * math.cos(a) + np.cross(d, g) * math.sin(a)
                w.part = "tusk" if m % 3 == 0 else "bone"
                w.plate(c + o * (15 * math.sqrt(m) + 6) + d * (9 + 3 * (m % 3)), d, W.unit(np.cross(d, o) + o * 0.4), (10, 10, 44), C if m % 3 == 0 else W.BLUE)
    spread(w, 84, clear, put)


def track(d):
    return d @ S - 0.52 + 0.10 * math.sin(4 * (d @ F))


def beast(q):
    r = math.sqrt(max(0.05, 1 - (0.52 - 0.10 * math.sin(4 * 0.84 * math.cos(q))) ** 2))
    return W.unit(S * (0.52 - 0.10 * math.sin(4 * r * math.cos(q))) + (F * math.cos(q) + UP * math.sin(q)) * r)


def mammoths(w):
    # who have come past to have a look
    for k in range(11):
        q = math.tau * k / 11 + 0.2
        d = beast(q)
        f = turned(d, -F * math.sin(q) + UP * math.cos(q))
        s = np.cross(d, f)
        K = 1.25 if k % 4 else 0.72
        c = d * (rise(d) + 3)
        P = lambda a, y, b: c + (f * a + d * y + s * b) * K
        w.part = "leg"
        for i in (-1, 1):
            for j in (-1, 1):
                stick(w, P(30 * i + 7 * i * j, 0, 17 * j), P(28 * i, 44, 17 * j), 17 * K, 17 * K, A)
        w.part = "hide"
        for m in range(4):
            hoop(w, P(-39 + 25 * m, 66 + (4, 9, 14, 18)[m], 0), f, d, (24, 31, 34, 31)[m] * K, 9, 24 * K, 8 * K, (A,) if m % 2 else (A, W.BLUE))
        w.part = "ear"
        hoop(w, P(62, 104, 0), W.unit(f + d * 0.2), d, 21 * K, 7, 32 * K, 7 * K, (A,), 0.15)
        w.plate(P(56, 130, 0), d, f, (26 * K, 12 * K, 28 * K), W.BLUE)
        for g in (-1, 1):
            w.plate(P(52, 104, 27 * g), W.unit(s * g + f * 0.3), d, (18 * K, 5 * K, 22 * K), A)
        w.part = "trunk"
        for m in range(4):
            stick(w, P(82 + 5 * m, 92 - 21 * m, 0), P(86 + 5 * m, 74 - 21 * m, 0), (13 - 1.6 * m) * K, (13 - 1.6 * m) * K, A)
        w.part = "tusk"
        for g in (-1, 1):
            p = (P(80, 82, 13 * g), P(100, 58, 23 * g), P(127, 54, 27 * g), P(143, 74, 18 * g), P(142, 96, 8 * g))
            for m in range(4):
                stick(w, p[m], p[m] + (p[m + 1] - p[m]) * 0.95, (8 - m) * K, (8 - m) * K, C)


def steppe(w):
    def paint(d, i, h):
        if abs(track(d)) < 0.18 or (i // 3 + h // 3) % 5 == 0:
            return ("trail", C if (i + h) % 3 else W.BLUE, False, 0)
        return ("snow", (A if d @ S > 0.3 else B) if (i + 2 * h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    village(w)
    mammoths(w)
    steppe(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    village(w)
    mammoths(w)
    steppe(w)
    core(w)
    air.fill(w, "tent", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "hat", "head", "arm", "man", "fire", "spot", "tusk", "jaw", "bone", "skin", "trunk", "ear", "hide", "leg", "trail", "snow", "core", "core")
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
    "whole": look(F * 860 + S * 640 + UP * 780, UP * 480, 104, UP),
    "house": look(UP * (R + 150) + F * 400 + S * 130, UP * (R + 120), 104, UP),
    "inside": look(UP * (R + 70) - F * 60 - S * 20, UP * (R + 110) + F * 160 + S * 50, 110, UP),
    "herd": look(beast(1.62) * (R + 150) + S * 190, beast(1.36) * (R + 70), 104, beast(1.5)),
    "up": look(UP * (R + 40) + F * 30, UP * (R + 330), 108, F),
    "far": look(-F * 860 - S * 620 + UP * 440, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Bones", "membrane": "Danse", "cytoplasm": ("Kindling", "even"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Goose", "Time", 5), ("Colinus", "Charge", 4), ("Squirrel", "Mass", 3), ("Gallus", "Space", 4), ("Ladybird", "Mass", 2))]
HIVES = []
