"""A hotel that is one long street of train carriages, and does not belong anywhere, going over a bridge at night with the lamps lit.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "youcangetsoupatthree"
SEED = 4392
NAME = "Somebody Has Taken My Slippers"
DESCRIPTION = "The beds fold out of the wall. There is a man at the end of the corridor on a very small seat, and he has got everybody's passport, and he knows what you all had for dinner. Somebody has stopped it by pulling the string. There are thirteen people in the next carriage and every one of them says that they were asleep."
ORIGIN = {
    "maker": "somebody whose own bed was a very long way off",
    "today": "six carriages, and a man on a small seat",
    "needs": "a bridge, and the middle of the night",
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


DECK = 150.0                                              # how high the bridge is
LONG = 246.0


def rise(d):
    x, z = flat(d)
    return R + 6 + 44 * smooth(150, 420, abs(z)) - 2 * math.sin(x / 60)


def bent(x):
    """d, f, s and the floor of the carriage there"""
    d, f, s = axes(x, 0)
    return d, f, s, d * (R + DECK + 24)


def carriage(w, x0, kind):
    """you can walk right along it"""
    n = 6
    for i in range(n):
        x = x0 + (LONG - 22) * ((i + 0.5) / n - 0.5) * 0.78       # it is higher up, so it is longer there
        d, f, s, c = bent(x)
        step = (LONG - 22) / n * 0.97
        w.part = "floor"
        w.plate(c, d, f, (132, 6, step), B if i % 2 else W.BLUE)
        w.part = "side"
        for g in (-1, 1):
            w.plate(c + s * 68 * g + d * 23, s, f, (42, 6, step), A)
            w.plate(c + s * 68 * g + d * 117, s, f, (24, 6, step), A)
            w.plate(c + s * 69 * g + d * 48, s, f, (6, 7, step), C)
            w.part = "sash"
            w.plate(c + s * 68 * g + d * 78 - f * step / 2, s, d, (9, 7, 52), A)
            w.part = "side"
        w.part = "ceiling"
        for g in (-1, 1):
            w.plate(c + s * 50 * g + d * 140, W.unit(d + s * g * 0.75), f, (52, 6, step), W.BLUE if i % 2 else A)
        w.plate(c + d * 154, d, f, (56, 6, step), A)
        w.part = "lamp"
        hoop(w, c + d * 136, d, f, 8, 6, 15, 4, (C,))
        inside(w, kind, i, x, d, f, s, c)
    for e in (-1, 1):                                             # and through there is the next one
        d, f, s, c = bent(x0 + e * (LONG - 14) * 0.39)
        w.part = "end"
        for g in (-1, 1):
            w.plate(c + s * 47 * g + d * 64, f, d, (40, 5, 120), A)
        w.part = "wheel"
        d, f, s, c = bent(x0 + e * 62)
        for g in (-1, 1):
            for m in (-1, 1):
                hoop(w, c - d * 17 + f * 17 * m + s * 46 * g, s, d, 11, 8, 9, 4, (W.BLUE,))


def inside(w, kind, i, x, d, f, s, c):
    if kind == "dinner":
        for g in (-1, 1):
            w.part = "table"
            w.plate(c + s * 43 * g + d * 34, d, f, (36, 4, 25), W.BLUE)
            w.plate(c + s * 43 * g + d * 18, f, d, (8, 5, 26), C)
            w.part = "candle"
            w.plate(c + s * 50 * g + d * 43, f, d, (4, 4, 13), C)
            hoop(w, c + s * 50 * g + d * 55, d, f, 6, 5, 9, 3, (C,), tilt=0.4)
            for m in (-1, 1):
                if (i * 2 + g + m) % 5 == 2:
                    continue
                w.part = "seat"
                w.plate(c + s * 43 * g + f * 19.5 * m + d * 17, d, s, (9, 7, 34), B)
            if (i + g) % 2:
                person(w, c + s * 29 * g + f * 2 + d * 4, d, s * g, (B, C)[i % 2], W.BLUE, (0.6, 1.3), 0.42)
        if i == 3:                                                # soup, at three
            person(w, c + d * 4, d, f, W.BLUE, W.BLUE, (1.5, 1.5), 0.9)
            w.part = "soup"
            w.plate(c + d * 62 + f * 40, d, s, (22, 5, 46), C)
        return
    if kind == "beds":
        w.part = "wall"
        w.plate(c + s * 13 + d * 97, s, f, (62, 4, 36), B)
        w.plate(c + s * 13 + d * 24, s, f, (34, 4, 36), B)
        if i % 2:
            w.plate(c + s * 40 + d * 66 + f * 17, f, d, (48, 4, 118), B)
        w.part = "bed"
        for h in (0, 1):                                          # they fold out of the wall
            w.plate(c + s * 45 + d * (31 + 47 * h), d, f, (36, 6, 35), C)
            w.plate(c + s * 45 + d * (39 + 47 * h), W.unit(d + s * 0.2), f, (28, 9, 27), W.BLUE if (i + h) % 2 else A)
        if i == 1:                                                # he knows what you had for dinner
            w.part = "stool"
            w.plate(c - s * 34 + d * 15, d, f, (17, 6, 17), C)
            person(w, c - s * 34 + d * 16, d, f, B, C, (0.7, 0.7), 0.72)
        if i == 4:
            person(w, c - s * 24 + d * 4, d, -f, W.BLUE, C, (0.4, 1.9), 0.82)
            w.part = "slipper"
            w.plate(c - s * 10 + d * 7 - f * 17, d, f, (7, 5, 15), C)
        return
    # the one that they were all asleep in
    for g in (-1, 1):
        w.part = "sofa"
        w.plate(c + s * 45 * g + d * 18, d, f, (32, 20, 33), C if i % 2 else B)
        w.plate(c + s * 60 * g + d * 40, s, f, (28, 7, 33), C if i % 2 else B)
        if (i + (g > 0)) % 2 == 0 or i == 2:
            person(w, c + s * 38 * g + d * 13, d, -s * g, (A, B, C)[(i + g) % 3], (W.BLUE, C)[i % 2], (1.0, 1.0), 0.66)


def engine(w, x0):
    for i in range(6):
        d, f, s, c = bent(x0 + 27 * i)
        w.part = "boiler"
        hoop(w, c + d * 66, f, d, 42, 14, 33, 8, (B, B, W.BLUE) if i % 2 else (B,), off=0.5 * (i % 2))
        w.part = "driver"
        if i % 2 == 0 and i < 5:
            for g in (-1, 1):
                hoop(w, c + d * 14 + s * 51 * g + f * 8, s, d, 28, 13, 8, 6, (C,))
                w.plate(c + d * 14 + s * 51 * g + f * 8, s, d, (7, 5, 46), C)
    d, f, s, c = bent(x0 + 27 * 5.8)
    w.part = "boiler"
    hoop(w, c + d * 66, f, d, 27, 10, 24, 8, (C,), tilt=0.9)
    w.part = "star"
    w.plate(c + d * 66 + f * 14, f, W.unit(d + s), (19, 6, 19), W.BLUE)
    d, f, s, c = bent(x0 + 27 * 4.6)
    w.part = "chimney"
    for h in range(2):
        hoop(w, c + d * (122 + 24 * h), d, f, 13 + 4 * h, 8, 23, 5, (B,), tilt=-0.2 * h)
    w.part = "smoke"
    for m in range(9):                                            # and it all goes back over the roof
        d, f, s, c = bent(x0 + 110 - 46 * m)
        hoop(w, c + d * (178 + 15 * math.sqrt(m)) + s * 8 * math.sin(m), W.unit(-f + d * 0.2), d, 17 + 4.4 * m ** 0.8, 9, 28, 6, (W.BLUE,), off=0.3 * m)
    d, f, s, c = bent(x0 - 20)
    w.part = "cab"
    for g in (-1, 1):
        w.plate(c + s * 52 * g + d * 70, s, f, (120, 6, 44), B)
    w.plate(c + d * 134, d, f, (118, 6, 58), B)
    person(w, c + s * 24 + d * 6, d, f, A, B, (1.5, 0.7), 0.9)
    w.part = "beam"
    b, f2, s2, c2 = bent(x0 + 27 * 6.4)
    for m in range(5):
        r = 9 + 6 * m
        w.plate(c2 + b * (66 - 7 * m) + f2 * (30 + 47 * m), b, f2, (r, r, 43), W.BLUE)


def train(w):
    for k, kind in enumerate(("beds", "dinner", "beds", "asleep", "beds")):
        carriage(w, -52 - 214 * (k - 1), kind)
    engine(w, 306)


def bridge(w):
    n = 28
    for k in range(n):
        x = math.tau * (R + 40) * k / n
        d, f, s = axes(x, 0)
        w.part = "deck"
        w.plate(d * (R + DECK - 9), d, f, (150, 13, math.tau * (R + DECK) / n * 0.96), W.BLUE if k % 2 else C)
        w.part = "track"
        for g in (-1, 1):
            w.plate(d * (R + DECK + 1) + s * 46 * g, d, f, (6, 6, math.tau * (R + DECK) / n * 0.96), W.BLUE)
        w.part = "pier"
        if k % 2:
            for h in range(2):
                hoop(w, d * (R + 26 + 48 * h), d, s, 46, 4, 46, 14, (C, W.BLUE) if h else (C,), flat=0.45, off=0.5)
        w.part = "arch"
        for g in (-1, 1):
            e, f2, s2 = axes(x + (-1) ** k * 32, 0)
            w.plate(e * (R + DECK - 38) + s2 * 52 * g, s2, W.unit(f2 * (-1) ** k + e * -0.9), (15, 12, 58), C)


def country(w):
    def clear(d, x, z):
        return abs(z) < 124

    def put(k, d, x, z):
        f = turned(d, -S if z > 0 else S)
        c = d * (rise(d) + 2)
        if k % 4 == 1:                                            # everybody else is in bed
            home(w, d, f, (W.BLUE, B)[k % 2], B, 0.9, 1 + k % 2, C)
            return
        w.part = "fir"
        for h in range(3):
            hoop(w, c + d * (34 + 27 * h), d, f, 27 - 8 * h, 7, 30, 6, (A, A, W.BLUE) if h == 1 else (A,), off=0.5 * (h % 2), tilt=0.75)
        w.part = "trunk"
        stick(w, c, c + d * 24, 9, 9, C)
    spread(w, 190, clear, put)


def river(w):
    def paint(d, i, h):
        x, z = flat(d)
        if abs(z) < 118:
            return ("water", A, (i + h) % 4 == 0, 0)
        if z > 0:
            return ("land", B, (i + h) % 2 == 0, 0)
        return ("land", C if d @ UP < 0.2 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    train(w)
    bridge(w)
    country(w)
    river(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    train(w)
    bridge(w)
    country(w)
    river(w)
    core(w)
    air.fill(w, "case", "train", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cup")
    land.first(w, "hat", "arm", "man", "slipper", "soup", "candle", "lamp", "stool", "table", "seat", "bed", "sofa", "star", "wheel", "chimney", "driver", "end", "sash", "wall", "ceiling", "side", "floor", "cab", "boiler", "beam", "smoke", "track", "arch", "pier", "deck", "trunk", "fir", "window", "roof", "house", "water", "land", "core", "core")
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
    "whole": look(F * 520 + S * 960 + UP * 860, UP * 540, 104, UP),
    "dinner": look(bent(50)[3] + bent(50)[0] * 84, bent(-140)[3] + bent(-140)[0] * 54, 104, bent(0)[0]),
    "beds": look(bent(-356)[3] + bent(-356)[0] * 104 - S * 20, bent(-230)[3] + bent(-230)[0] * 50 - S * 6, 104, bent(-320)[0]),
    "engine": look(at(640, 130, DECK + 130), at(400, 0, DECK + 80), 104, axes(560, 0)[0]),
    "bridge": look(at(-500, 250, DECK + 110), at(-240, 0, DECK + 70), 104, axes(-420, 0)[0]),
    "far": look(-F * 860 - S * 760 + UP * 560, UP * 400, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Viaduct", "cytoplasm": ("Snowflake", "even"), "sky": "Lamplighters"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pineapple", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Time", 4), ("Caligo", "Mass", 4), ("Zeus", "Space", 4), ("Vipera", "Charge", 4), ("Aix", "Charge", 4))]
HIVES = []
