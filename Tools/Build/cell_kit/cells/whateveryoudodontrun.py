"""Stepping stones in the shape of turtles, all the way across a fast river, with people jumping from one to the next.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whateveryoudodontrun"
SEED = 4291
NAME = "Go On, It Is Only Stones"
DESCRIPTION = "There are two rows of them across the river, and in between the plain ones somebody has carved turtles as big as a car, all swimming upstream. Schoolchildren go over without looking. A man with a cake box has got as far as the ninth turtle, where the gap is a bit wider, and he is thinking about it. A dog has gone over four times to show him. Herons stand on the ones that nobody uses. Fly low up the river between the two rows, round the biggest turtle, and through under the bridge that everybody else takes"
ORIGIN = {
    "maker": "a gardener with a sense of humour",
    "today": "a fast river, and a good many turtles",
    "needs": "somebody to go first",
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


WET = 0.45


def bank(d):
    return abs(d @ S) + 0.03 * math.sin(4 * math.atan2(d @ F, d @ UP) + 2 * (d @ S > 0))


def rise(d):
    q = bank(d)
    return R + 4 + 40 * smooth(WET, WET + 0.05, q) + 20 * smooth(0.62, 0.95, q) * (1 + math.sin(6 * d @ F - 4 * d @ UP))


ROWS = (0.0, 1.35, 2.75, -1.35, -2.6)
SPOTS = (-216, -144, -72, 0, 72, 144, 216)


def turtle(w, x, z, k, t0, hue, n):
    d, f, s = axes(x, z, t0)
    c = at(x, z, 0, t0)
    w.part = "shell"
    w.plate(c + d * 46 * k, d, f, (30 * k, 8 * k, 30 * k), W.BLUE)
    for h, (r, y, tilt) in enumerate(((26, 41, 0.35), (37, 29, 1.1))):
        m = 6 + 3 * h
        for j in range(m):
            a = math.tau * (j + 0.5 * h) / m
            o = f * math.cos(a) * 1.14 + s * math.sin(a)
            w.plate(c + (o * r + d * y) * k, W.unit(d + W.unit(o) * tilt), np.cross(d, W.unit(o)), (21 * k, 8 * k, math.tau * r * k / m * 0.96), hue if (j + h) % 3 else W.BLUE)
    for g in (-1, 1):
        w.part = "flipper"
        for x2, turn, long in ((27, 0.5, 44), (-29, -0.6, 30)):
            v = W.unit(s * g + f * turn)
            w.plate(c + (f * x2 + s * g * 43 + d * 12 + v * 6) * k, d, v, (19 * k, 9 * k, long * k), hue)
    w.part = "face"
    for g in (-1, 1):
        w.plate(c + (f * 76 + s * g * 9 + d * 31) * k, W.unit(s * g + d * 0.6), f, (6 * k, 5 * k, 6 * k), C if hue != C else B)
    w.plate(c + (f * 50 + d * 20) * k, W.unit(d - f * 0.3), f, (15 * k, 13 * k, 20 * k), hue)
    w.plate(c + (f * 70 + d * 25) * k, d, f, (22 * k, 18 * k, 26 * k), hue)


def stone(w, x, z, t0):
    d, f, s = axes(x, z, t0)
    w.part = "stone"
    w.plate(at(x, z, 27, t0), d, W.unit(f + s * 0.12 * math.sin(z)), (54, 34, 54), W.BLUE)
    w.plate(at(x, z, 46, t0), d, f, (46, 4, 46), C)


def wash(w, x, z, t0, k):
    # it goes past on both sides in a hurry
    for g in (-1, 1):
        for j in range(5):
            d, f, s = axes(x - 40 - 34 * j, z + g * (34 * k - 3 * j), t0)
            w.part = "foam"
            w.plate(at(x + 14 - 34 * j, z + g * (39 * k - 4 * j), 10, t0), W.unit(d + s * g * 0.25), W.unit(f - s * g * 0.12), (11 - j, 9, 31), W.BLUE)


def rows(w):
    for r, t0 in enumerate(ROWS):
        for q, x in enumerate((-78, 78)):
            for i, z in enumerate(SPOTS):
                if r == 0 and q == 1 and i in (2, 3, 4):
                    continue
                if (i + q + r) % 2:
                    turtle(w, x, z, 0.72, t0, C if q else B, i)
                else:
                    stone(w, x, z, t0)
                wash(w, x, z, t0, 0.8)
    turtle(w, 112, 0, 2.1, 0.0, C, 0)                            # as big as a car
    wash(w, 60, 0, 0.0, 2.1)


def across(w):
    n = 0
    for r, t0 in enumerate(ROWS):
        for q, x in enumerate((-78, 78)):
            for i in range(7):
                z = SPOTS[i]
                if r == 0 and q == 1 and i in (2, 3, 4):
                    continue
                n += 1
                if (3 * i + 2 * q + r) % 4 == 0:
                    if n % 3 == 0:
                        d, f, s = axes(x, z, t0)                  # nobody uses this one
                        c = at(x, z, 50, t0)
                        w.part = "heron"
                        stick(w, c, c + d * 44, 5, 5, C)
                        w.plate(c + d * 58 - f * 6, W.unit(d + f * 0.5), f, (17, 15, 44), W.BLUE)
                        stick(w, c + d * 62 + f * 12, c + d * 96 + f * 15, 8, 8, W.BLUE)
                        w.plate(c + d * 99 + f * 32, d, f, (6, 6, 32), C)
                    continue
                g = 1 if (i + r + q) % 3 else -1
                jump = i < 6 and (i + r) % 2 == 0
                zz = z + (36 if jump else 0)
                hh = 88 if jump else 50
                d, f, s = axes(x, zz, t0)
                person(w, at(x, zz, hh, t0), d, W.unit(s * g + (d * 0.0)), (A, W.BLUE, C, B)[n % 4], (C, B, W.BLUE)[n % 3], (2.0, 2.0) if jump else ((1.4, 0.6), (0.4, 0.4), (1.7, 1.7))[n % 3], 0.6 if q == 0 and r == 0 else 0.85)
    d, f, s = axes(78, 144)                                       # there is a cake in there
    w.part = "cake"
    w.plate(at(78, 104, 122), d, s, (34, 24, 34), C)
    w.plate(at(78, 104, 137), d, s, (36, 4, 8), B)
    d, f, s = axes(112, 0)
    c = at(112, 0, 108)
    w.part = "dog"                                                # look, like this
    w.plate(c + d * 31, d, s, (18, 19, 48), B)
    w.plate(c + d * 50 + s * 33, W.unit(d - s * 0.3), s, (17, 16, 26), B)
    w.plate(c + d * 54 - s * 32, s, W.unit(d - s * 0.5), (6, 6, 30), B)
    for g in (-1, 1):
        for q in (-1, 1):
            stick(w, c + s * 18 * q + f * 6 * g + d * 22, c + s * 21 * q + f * 6 * g, 6, 6, B)
        w.plate(c + d * 60 + s * 26 + f * 9 * g, f, d, (9, 5, 15), W.BLUE)


def bridge(w):
    for t0, hue in ((0.66, B), (-2.0, C)):
        for i in range(15):
            z = 40 * (i - 7)
            h = 150 - 0.00125 * z * z
            d, f, s = axes(0, z, t0)
            u = W.unit(d + s * 0.0045 * z)
            v = np.cross(f, u)
            w.part = "bridge"
            for x in (-23, 23):
                w.plate(at(x, z, h, t0), u, v, (44, 13, 39), W.BLUE)
            for g in (-1, 1):
                w.plate(at(g * 50, z, h + 18, t0), f, v, (34, 9, 38), hue)
            if i in (3, 7, 11):
                w.part = "pier"
                for y in range(3):
                    w.plate(at(0, z, 18 + 36 * y, t0), s, d, (92, 22, 34), hue if y % 2 else W.BLUE)
            if i % 2:
                person(w, at(18 * (-1) ** (i // 2), z, h + 8, t0), d, s * (-1) ** (i // 2), (C, A, B)[i % 3], (B, C)[i % 2], (0.4, 0.8), 0.85)


def banks(w):
    made = []
    k = 0
    for i in range(300):
        z = 1 - 2 * (i + 0.5) / 300
        a = 2.399963 * i
        d = W.unit(S * z + (F * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z))
        if bank(d) < WET + 0.13 or any(d @ e > 0.952 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, -S * math.copysign(1, d @ S))
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        if k % 3:
            w.part = "trunk"                                      # willows
            stick(w, c, c + d * 92, 15, 15, C)
            w.part = "willow"
            hoop(w, c + d * 104, d, f, 24, 7, 40, 8, (B,), 1.1)
            for j in range(8):
                g = math.tau * j / 8
                o = f * math.cos(g) + s * math.sin(g)
                for h in range(2):
                    w.plate(c + o * (45 + 7 * h) + d * (82 - 38 * h), W.unit(o + d * 0.25), d, (24, 6, 36), B)
        else:
            w.part = "bench"
            w.plate(c + d * 20, d, s, (22, 7, 90), W.BLUE)
            w.plate(c + d * 36 - f * 14, f, s, (22, 6, 90), C)
            for g in (-1, 1):
                person(w, c + s * g * 25 - d * 14 + f * 6, d, f, (B, C)[k % 2], (W.BLUE, B)[(k + g) % 2], (0.6, 0.6), 0.85)


def water(w):
    def paint(d, i, h):
        q = bank(d)
        if q < WET:
            return ("river", A, q < 0.36 and (i + 2 * h) % 3 == 0 and min(abs(math.atan2(math.sin(math.atan2(d @ F, d @ UP) - t), math.cos(math.atan2(d @ F, d @ UP) - t))) for t in ROWS) > 0.5, 0)
        if q < WET + 0.09:
            return ("shore", C, False, 0)
        return ("grass", C if q > 0.86 else B if (i + h) % 3 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    across(w)
    rows(w)
    bridge(w)
    banks(w)
    water(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="flower")
    land.first(w, "face", "hat", "head", "arm", "man", "cake", "dog", "heron", "flipper", "shell", "stone", "bench", "trunk", "willow", "bridge", "pier", "foam", "river", "shore", "grass", "core")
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
    "whole": look(-F * 560 + S * 520 + UP * 960, UP * 440, 104, UP),
    "row": look(at(-170, 170, 190), at(20, -70, 60), 104, UP),
    "great": look(at(250, 150, 270), at(105, 0, 80), 104, UP),
    "low": look(at(-330, 0, 120), at(0, 0, 80), 104, UP),
    "bridge": look(at(-120, 40, 90, 0.66), at(60, 0, 110, 0.66), 104, at(0, 0, 0, 0.66)),
    "far": look(F * 780 - S * 640 + UP * 560, UP * 250, 104, UP),
}
PARTS = {"nucleus": "Tortoises", "membrane": "Bigcoaster", "cytoplasm": ("Splashing", "streams"), "sky": "Pagodas"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Egret", "Space", 4), ("Caddis", "Time", 4), ("Minnow", "Charge", 5), ("Argyroneta", "Mass", 4), ("Pipa", "Charge", 4))]
HIVES = []
