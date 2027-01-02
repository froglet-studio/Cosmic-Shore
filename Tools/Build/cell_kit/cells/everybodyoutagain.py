"""A race across a wide river full of broken ice, in a boat that has to be picked up and carried half of the way.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodyoutagain"
SEED = 4283
NAME = "Everybody Out, Everybody In Again"
DESCRIPTION = "It used to be how the post got over. The river is a mile wide and it is full of ice that is going somewhere else, so you paddle where there is water, and where there is ice you all jump out and run with the boat, with one foot in it and one foot out. There are thirty boats, and nobody is going in a straight line. A steam ferry is stuck in the middle with everybody on it cheering. Fly over the ice between the boats, round the ferry, and up the bank under the flags"
ORIGIN = {
    "maker": "the post, which had to get across",
    "today": "a boat with a flat bottom and five people",
    "needs": "soup on the other side",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.34], [0.92, 0.20, 0.32])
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


HALF = 0.60


def rise(d):
    y = abs(d @ S)
    return R + 2 + 30 * smooth(HALF - 0.02, HALF + 0.06, y)


def ferry(w):
    d = UP
    f = W.unit(F * 0.9 + S * 0.42)
    s = np.cross(d, f)
    c = d * (R + 10)

    def at(x, z, h):
        return c + f * x + s * z + d * h
    w.part = "hull"
    n = 11
    for i in range(n):
        x = 37 * (i - 5)
        q = 1 - (abs(i - 5) / 5.7) ** 3
        for h in range(3):
            for m in (-1, 1):
                w.plate(at(x, m * (58 + 4 * h) * q, 14 + 25 * h - 14 * (abs(i - 5) / 5) ** 2 * 0), W.unit(s * m - d * 0.12 + f * 0.5 * (i - 5) / 5 * (abs(i - 5) > 2)), W.unit(f - s * m * 0.55 * (i - 5) / 5 * (abs(i - 5) > 2)), (24, 9, 38), B if h < 2 else W.BLUE)
        w.plate(at(x, 0, 78), d, f, (124 * q, 8, 35), W.BLUE)
    w.part = "cabin"
    for r in range(2):
        for i in range(5 - r):
            x = 44 * (i - 2 + r * 0.5)
            for m in (-1, 1):
                w.plate(at(x, m * (38 - 8 * r), 100 + 38 * r), s, f, (35, 8, 41), C if i % 2 else W.BLUE)
        for m in (-1, 1):
            w.plate(at(m * (112 - 22 * r), 0, 100 + 38 * r), f, s, (35, 8, 76 - 16 * r), W.BLUE)
        for i in range(5 - r):
            w.plate(at(46 * (i - 2 + r * 0.5), 0, 121 + 38 * r), d, f, (92 - 16 * r, 7, 44), B)
    w.part = "funnel"
    for h in range(4):
        hoop(w, at(-12, 0, 176 + 30 * h), d, f, 25, 8, 28, 8, (C,) if h != 2 else (W.BLUE,))
    w.part = "steam"
    p = at(-12, 0, 306)
    for j in range(6):
        v = W.unit(d - f * (0.3 + 0.14 * j))
        hoop(w, p, v, s, 24 + 8 * j, 6 + j // 2, 26, 7, (W.BLUE,), 0.1)
        p = p + v * (32 + 4 * j)
    for i in range(16):                                           # they have been here since Tuesday
        x = 24 * (i - 7.5)
        m = 1 if i % 2 else -1
        q = 1 - (abs(x) / 211) ** 3
        person(w, at(x, m * 49 * q, 82), d, s * m, (A, C, B)[i % 3], (C, W.BLUE, A)[i % 3], (2.6, 2.4) if i % 3 else (0.6, 2.7), 0.8)


def floes(d):
    return math.sin(7 * d @ F + 2 * math.sin(4 * d @ S)) + math.sin(8 * d @ UP + 3 * d @ S)


def boat(w, d, f, i, ice):
    s = np.cross(d, f)
    k = 1.2
    u = W.unit(d + s * (0.24 if ice else 0.0) + f * (0.10 if ice else 0.0))
    s = np.cross(u, f)
    f = np.cross(s, u)
    s = np.cross(u, f)
    c = d * (R + (31 if ice else 14))
    hue = (C, B, C)[i % 3]

    def at(x, z, h):
        return c + (f * x + s * z + u * h) * k
    w.part = "canoe"
    for j in range(6):
        x = 31 * j - 77
        y = (12, 20, 24, 24, 20, 11)[j]
        up = (12, 2, 0, 0, 2, 14)[j]
        for m in (-1, 1):
            w.plate(at(x, m * y, 13 + up), W.unit(s * m - u * 0.4), W.unit(f + s * m * 0.14 * (2.5 - j)), (24 * k, 6 * k, 30 * k), hue if j != 2 else W.BLUE)
        w.plate(at(x, 0, 2 + up), u, f, (1.7 * y * k, 6 * k, 30 * k), W.BLUE)
    for j in range(5):
        m = 1 if j % 2 else -1
        x = 27 * j - 56
        shirt = (A, B)[i % 2]
        if ice:                                                   # one foot in and one foot out
            person(w, at(x, m * 31, -14), W.unit(d + f * 0.45), f, shirt, C if hue != C else A, (1.9, 1.3), 0.86 * k)
        else:
            person(w, at(x, m * 8, 4), W.unit(d + f * 0.25 * math.sin(i)), f, shirt, C if hue != C else A, (1.7, 1.2), 0.66 * k)
            w.part = "paddle"
            stick(w, at(x + 22, m * 8, 64), at(x + 26, m * 44, -4), 5, 5, W.BLUE)
            w.plate(at(x + 26, m * 47, -8), f, u, (15, 5, 26), hue)


def race(w):
    n = 0
    made = [UP]
    for i in range(260):
        t = math.tau * ((i * 0.618034) % 1.0)
        y = 0.52 * (2 * ((i * 0.7548777) % 1.0) - 1)
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.sqrt(1 - y * y) + S * y)
        if any(d @ e > (0.82 if e is UP else 0.915) for e in made):
            continue
        made.append(d)
        n += 1
        v = -UP * math.sin(t) + F * math.cos(t)
        boat(w, d, turned(d, S * 1.0 + v * 0.9 * math.sin(2.7 * n)), n, n % 5 > 1)
        if n % 5 > 1:
            slab(w, d, 104, n, 13)
    return made


def slab(w, d, r, i, h):
    f = turned(d, F * math.cos(i) + S * math.sin(i) + UP * 0.1)
    w.part = "floe"
    t = np.cross(d, f)
    for j, y, long in ((0, 0.0, 1.30), (1, 0.52, 0.86), (2, -0.52, 0.74)):
        e = W.unit(d * R + t * r * y + f * r * 0.12 * j * math.sin(i))
        w.plate(e * (R + h), W.unit(e + f * 0.04 * math.sin(i)), turned(e, f), (r * (0.66 if j == 0 else 0.34), 15, r * long), W.BLUE)


def ice(w):
    made = []
    n = 0
    for i in range(900):
        t = math.tau * ((i * 0.618034 + 0.17) % 1.0)
        y = 0.57 * (2 * ((i * 0.7548777 + 0.4) % 1.0) - 1)
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.sqrt(1 - y * y) + S * y)
        if floes(d) < -0.55 or any(d @ e > 0.980 for e in made):
            continue
        made.append(d)
        n += 1
        slab(w, d, 72 + 12 * (n % 3), n, 12)
        if n % 6 == 0:                                            # where two of them had an argument
            f = turned(d, F * math.sin(n) + UP * math.cos(n))
            w.part = "ridge"
            for m in (-1, 1):
                w.plate(d * (R + 47) + f * m * 24, W.unit(f * m + d * 0.7), np.cross(d, f), (44, 11, 52), W.BLUE if m > 0 else A)


def banks(w):
    n = 46
    for m in (-1, 1):
        for i in range(n):
            t = math.tau * (i + 0.5 * (m > 0)) / n
            u = UP * math.cos(t) + F * math.sin(t)
            y = HALF + 0.09
            d = W.unit(u * math.sqrt(1 - y * y) + S * m * y)
            f = turned(d, -S * m)
            if i % 3 == 0:
                w.part = "flag"
                stick(w, d * (R + 30), d * (R + 188), 7, 7, C)
                g = np.cross(d, f)
                for j in range(3):
                    w.plate(d * (R + 166) + g * (24 + 26 * j) + f * 6 * math.sin(2 * j + i), W.unit(f + g * 0.3 * math.cos(2 * j + i)), g, (40 - 5 * j, 5, 27), (C, W.BLUE, B)[j] if i % 2 else (B, W.BLUE, C)[j])
            else:
                person(w, d * (R + 34), d, f, (B, A, C)[i % 3], (C, B, W.BLUE)[(i // 3) % 3], (2.6, 2.6) if i % 2 else (0.6, 2.3), 1.0)
    made = []
    k = 0
    for i in range(520):
        z = 1 - 2 * (i + 0.5) / 520
        q = math.sqrt(1 - z * z)
        a = 2.399963 * i
        if abs(z) < HALF + 0.17:
            continue
        d = W.unit(S * z + (F * math.cos(a) + UP * math.sin(a)) * q)
        if any(d @ e > 0.970 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, -S * math.copysign(1, z))
        s = np.cross(d, f)
        c = d * (R + 34)
        big = abs(z) > 0.985
        hue = (W.BLUE, C, B, B)[k % 4]
        tall = 4 if big else 1 + k % 3
        w.part = "window"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + f * 35 + s * m * 18 + d * (24 + 42 * h), f, d, (16, 6, 23), C if hue != C else A)
        w.part = "house"
        for h in range(tall):
            for m in (-1, 1):
                w.plate(c + f * m * 29 + d * (22 + 42 * h), f, s, (40, 8, 78), hue)
                w.plate(c + s * m * 39 + d * (22 + 42 * h), s, f, (40, 8, 48), hue)
        w.part = "roof"                                           # they are all like this, because of the snow
        for m in (-1, 1):
            w.plate(c + f * m * 18 + d * (42 * tall + 30), W.unit(f * m + d * 0.55), s, (70, 8, 90), B)


def river(w):
    def paint(d, i, h):
        y = abs(d @ S)
        if y < HALF:
            return ("river", A if floes(d) < 0.35 else W.BLUE, False, 0)
        return ("bank", W.BLUE if (i + h) % 3 else C, (i + 2 * h) % 2 == 0 and y > 0.72, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ferry(w)
    race(w)
    banks(w)
    ice(w)
    river(w)
    core(w)
    air.fill(w, "snowman", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "paddle", "man", "flag", "canoe", "steam", "funnel", "cabin", "hull", "window", "roof", "house", "ridge", "floe", "river", "bank", "core")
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
    "whole": look(F * 720 + S * 460 + UP * 860, UP * 380, 104, UP),
    "boats": look(run(1.05, -120, 190), run(1.55, 60, 30), 104, run(1.2, 0, 0)),
    "ferry": look(UP * (R + 200) + F * 360 - S * 210, UP * (R + 110), 104, UP),
    "low": look(run(2.3, 30, 95), run(2.9, -40, 40), 104, run(2.5, 0, 0)),
    "bank": look(W.unit(F * 0.7 + UP * 0.5 + S * 0.35) * (R + 240), W.unit(F * 0.5 + UP * 0.7 + S * 0.85) * (R + 60), 104, UP),
    "far": look(-F * 900 + S * 380 + UP * 500, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Penguinslide", "cytoplasm": ("Rink", "layers"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Holly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Carassius", "Time", 4), ("Pipa", "Space", 4), ("Matamata", "Charge", 4), ("Clawfish", "Mass", 4), ("Cygnus", "Space", 4))]
HIVES = []
