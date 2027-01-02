"""Two hundred old underground carriages on the bottom of the sea, with the doors taken off, and somebody living in every one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindthegaptherearefish"
SEED = 4400
NAME = "This Train Is Not in Service"
DESCRIPTION = "They pushed them off a boat one at a time, and they went down like bread. For one year there was nothing. Then it was mussels, all over the maps, and after the mussels came the crabs, and after the crabs came everybody. The seats have gone but the poles are still there to hold on to. There is a very big grouper in the driver's cab, and he has not moved since August."
ORIGIN = {
    "maker": "somebody with too many trains and somebody with not enough fish",
    "today": "two hundred carriages and a very big splash",
    "needs": "one year of nothing at all",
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


LONG = 236.0


def rise(d):
    x, z = flat(d)
    return R + 12 + 11 * math.sin(x / 96 + math.sin(z / 120)) + 9 * math.sin(z / 81)


def carriage(w, c, v, u, k, full=True):
    """c is the middle of the floor, v goes along, u is up"""
    v = W.unit(v)
    u = W.unit(u - v * (u @ v))
    s = np.cross(u, v)
    P = lambda a, y, b=0.0: c + v * a + u * y + s * b
    hue = (W.BLUE, A)[k % 2]
    n = 5
    for i in range(n):
        a = LONG * ((i + 0.5) / n - 0.5)
        step = LONG / n * 0.95
        w.part = "floor"
        w.plate(P(a, 0), u, v, (80, 6, step), W.BLUE)
        w.part = "roof"
        w.plate(P(a, 90), u, v, (46, 6, step), hue)
        for g in (-1, 1):
            w.plate(P(a, 82, 34 * g), W.unit(u + s * g), v, (27, 6, step), hue)
            if i in (1, 3):                                       # they took the doors off
                w.part = "stripe"
                for m in (-1, 1):
                    w.plate(P(a + 20 * m, 40, 42 * g), s, u, (7, 7, 70), C)
                w.part = "roof"
                continue
            w.part = "wall"
            w.plate(P(a, 17, 42 * g), s, v, (30, 6, step), hue)
            w.part = "stripe"
            w.plate(P(a, 37, 42 * g), s, v, (7, 7, step), C)
            w.part = "wall"
            w.plate(P(a, 70, 42 * g), s, v, (12, 6, step), hue)
            w.plate(P(a, 53, 42 * g), s, u, (7, 6, 20), hue)
            w.part = "roof"
    w.part = "pole"
    if full:
        for i in range(4):
            stick(w, P(-78 + 52 * i, 4), P(-78 + 52 * i, 86), 4, 4, C)
    w.part = "face"
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(P(LONG / 2 * e, 43, 31 * g), v, u, (17, 6, 80), hue)
        w.plate(P(LONG / 2 * e, 78), v, s, (14, 6, 42), C)
    grow(w, P, u, s, v, k)


def grow(w, P, u, s, v, k):
    # after the mussels came the crabs, and after the crabs came everybody
    for m in range(7):
        a = -96 + 32 * m + 9 * math.sin(3 * m + k)
        o = P(a, 94, 20 * math.sin(2.3 * m + k))
        kind = (m + k) % 4
        if kind == 0:
            w.part = "fan"
            for i in range(5):
                q = 0.45 * (i - 2)
                e = W.unit(u * math.cos(q) + v * math.sin(q))
                w.plate(o + e * 36, s, e, (10, 4, 44), B)
        elif kind == 1:
            w.part = "tube"
            for i in range(3):
                e = W.unit(u + v * 0.3 * (i - 1) + s * 0.2 * math.sin(i))
                hoop(w, o + v * 11 * (i - 1) + e * (14 + 5 * i), e, v, 7, 6, 27 + 9 * i, 4, (C, C, B))
        elif kind == 2:
            w.part = "brain"
            hoop(w, o + u * 5, u, v, 15, 8, 14, 7, (B, W.BLUE))
            hoop(w, o + u * 15, u, v, 8, 6, 12, 7, (B,), tilt=0.8)
        else:
            w.part = "weed"
            for i in range(3):
                e = W.unit(u + v * 0.35 * math.sin(m + i) + s * 0.3 * math.cos(2 * i + m))
                w.plate(o + v * 9 * (i - 1) + e * 32, s, e, (8, 4, 60), A)


def pile(w):
    # the first few are standing on each other
    d = UP
    base = R + 26
    carriage(w, UP * (base + 6), F, UP, 0)
    carriage(w, UP * (base + 16) + S * 128, F * 0.9 + S * 0.3 + UP * 0.14, UP + S * 0.1, 1)
    carriage(w, UP * (base + 10) - S * 142, F - S * 0.25, UP - S * 0.18, 1)
    carriage(w, UP * (base + 112) + S * 8, S + F * 0.25, UP, 2)
    carriage(w, UP * (base + 122) - F * 208, UP * 0.92 + F * 0.42, -F + UP * 0.4, 3)
    n = 0
    for k in range(17):
        z = 1 - 2 * (k + 3.2) / 20.5
        q = 2.399963 * k + 0.7
        r = math.sqrt(max(0.0, 1 - z * z))
        d = W.unit(UP * z + (F * math.cos(q) + S * math.sin(q)) * r)
        if d @ UP > 0.72:
            continue
        f = turned(d, UP * math.sin(2 * k) + F * math.cos(k) + S * 0.4)
        lean = (0.0, 0.16, -0.12, 0.34)[k % 4]
        roll = (0.0, 0.3, -0.2, 1.2)[(k // 2) % 4]
        carriage(w, d * (rise(d) + 22 + 90 * abs(lean)), W.unit(f + d * lean), W.unit(d + np.cross(d, f) * roll), k, full=k % 2 == 0)


def coming_down(w):
    # and here is another one
    c = UP * (R + 440) + F * 250 - S * 60
    v = W.unit(F * 0.8 - UP * 0.62 + S * 0.2)
    carriage_plain(w, c, v, W.unit(UP + F * 0.6))
    w.part = "bubble"
    for k in range(26):
        o = c + UP * (56 + 4.0 * k) + F * (54 * math.sin(2.1 * k)) + S * (44 * math.cos(1.7 * k))
        r = 5 + 4 * (k % 3)
        hoop(w, o, W.unit(UP + F * math.sin(k)), S, r, 6, r * 1.1, 3.5, (W.BLUE,))


def carriage_plain(w, c, v, u):
    s = np.cross(u - v * (u @ v), v)
    s = W.unit(s)
    u = np.cross(v, s)
    P = lambda a, y, b=0.0: c + v * a + u * y + s * b
    for i in range(5):
        a = LONG * ((i + 0.5) / 5 - 0.5)
        step = LONG / 5 * 0.95
        w.part = "floor"
        w.plate(P(a, 0), u, v, (80, 6, step), W.BLUE)
        w.part = "roof"
        w.plate(P(a, 88), u, v, (76, 6, step), A)
        for g in (-1, 1):
            w.part = "wall"
            w.plate(P(a, 18, 42 * g), s, v, (30, 6, step), A)
            w.plate(P(a, 71, 42 * g), s, v, (20, 6, step), A)
            w.part = "stripe"
            w.plate(P(a, 37, 42 * g), s, v, (7, 7, step), C)


def fish(w, p, f, k, hue, tail):
    u = W.unit(UP - f * (UP @ f)) if abs(f @ UP) < 0.95 else F
    s = np.cross(u, f)
    w.part = "fish"
    w.plate(p, s, f, (13 * k, 7 * k, 27 * k), hue)
    w.plate(p - f * 19 * k, s, u, (9 * k, 4 * k, 17 * k), tail)


def everybody(w):
    # he has not moved since August
    c = UP * (R + 78) - F * 74
    w.part = "grouper"
    for h, (a, r) in enumerate(((-34, 13), (-14, 25), (10, 30), (33, 25), (50, 17))):
        hoop(w, c + F * a, F, UP, r, 9, 21, 7, (B, B, C) if h % 2 else (B,), flat=0.72, off=0.5 * (h % 2), tilt=(-0.4, -0.2, 0, 0.3, 0.4)[h])
    w.plate(c - F * 54, S, UP, (22, 6, 42), B)
    for g in (-1, 1):
        w.part = "eye"
        w.plate(c + F * 38 + S * 20 * g + UP * 13, S * g, UP, (12, 6, 12), C)
        w.plate(c + F * 39 + S * 24 * g + UP * 13, S * g, UP, (6, 4, 6), A)
        w.part = "grouper"
        w.plate(c + F * 8 + S * 27 * g - UP * 8, W.unit(S * g + F * 0.5), F, (17, 4, 22), B)
    n = 0
    for k in range(150):                                          # going through the doors in the right order
        t = k / 150 * math.tau * 2
        a = 190 * math.sin(t) + 14 * math.sin(7 * k)
        z = 150 * math.sin(2 * t + 0.4) + 12 * math.cos(5 * k)
        y = R + 196 + 42 * math.sin(3 * t) + 13 * math.sin(3 * k)
        g = W.unit(F * 190 * math.cos(t) + S * 300 * math.cos(2 * t + 0.4) + UP * 126 * math.cos(3 * t))
        fish(w, UP * y + F * a + S * z, g, 0.86, C if k % 5 else B, C)
    for k in range(70):
        q = math.tau * k / 70
        d = W.unit(UP * math.cos(q) + S * math.sin(q) + F * 0.24 * math.sin(4 * q) + F * 0.05 * math.sin(9 * k))
        g = turned(d, -UP * math.sin(q) + S * math.cos(q))
        fish(w, d * (R + 178 + 22 * math.sin(3 * k)), g, 1.25, A if k % 4 else W.BLUE, C)
    w.part = "crab"
    for k in range(18):
        d = W.unit(UP * math.cos(0.9 * k) + F * math.sin(1.3 * k + 1) + S * math.sin(0.7 * k))
        f = turned(d, UP + F * 0.3)
        s = np.cross(d, f)
        c = d * (rise(d) + 16)
        w.plate(c, d, s, (19, 10, 27), C)
        for g in (-1, 1):
            w.plate(c + s * 21 * g + f * 14, d, W.unit(f - s * g * 0.4), (9, 8, 17), C)
            for m in range(3):
                w.plate(c + s * 20 * g - f * 8 * (m - 0.6), W.unit(d + s * g), W.unit(s * g - d * 0.5), (3.5, 3.5, 17), B)


def bottom(w):
    def paint(d, i, h):
        if d @ F < -0.45:
            return ("sand", B if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        if d @ S > 0.62:
            return ("sand", A, (i + h) % 2 == 0, 0)
        return ("sand", C if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0 and d @ UP < 0.9, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (A, 0))


def build(w):
    everybody(w)
    pile(w)
    coming_down(w)
    bottom(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    everybody(w)
    pile(w)
    coming_down(w)
    bottom(w)
    core(w)
    air.fill(w, "fish", "train", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="case")
    land.first(w, "eye", "grouper", "pole", "crab", "fish", "bubble", "fan", "tube", "brain", "weed", "stripe", "face", "floor", "wall", "roof", "sand", "core", "core")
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
    "whole": look(F * 460 + S * 960 + UP * 960, UP * 560, 104, UP),
    "through": look(UP * (R + 92) + F * 98, UP * (R + 80) - F * 80, 104, UP),
    "pile": look(UP * (R + 260) + F * 300 + S * 190, UP * (R + 110), 104, UP),
    "fish": look(UP * (R + 330) - F * 60 - S * 250, UP * (R + 150) + S * 40, 104, UP),
    "down": look(UP * (R + 330) + F * 60 + S * 90, UP * (R + 460) + F * 260 - S * 50, 104, UP),
    "far": look(-F * 860 - S * 700 + UP * 620, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Sunkencity", "cytoplasm": ("Minnow", "even"), "sky": "Colony"}
FLORA = [
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gurnard", "Space", 4), ("SlipperLobster", "Mass", 4), ("EagleRay", "Time", 2), ("Cowfish", "Charge", 4), ("Cucumaria", "Time", 4))]
HIVES = []
