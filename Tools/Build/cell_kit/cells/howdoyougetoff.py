"""A race round a town square on bicycles with one enormous wheel and one tiny one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "howdoyougetoff"
SEED = 4213
NAME = "Nobody Has Told Them How to Stop"
DESCRIPTION = "A race round a town square on bicycles with one enormous wheel and one tiny one. You climb up the back while it is already going. It is a long way up, and there is a good view, and nothing to put your feet on when it goes downhill. They all have stiff collars and moustaches. The brass band has been told to keep playing until somebody falls off."
ORIGIN = {
    "maker": "somebody who made the front wheel a bit bigger",
    "today": "everybody else, who made it bigger than that",
    "needs": "somewhere soft",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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


def rise(d):
    return R - 6


K = 1.72


def wheel(w, c, s, u, r, spokes, thick, turn, col):
    n = max(8, round(r / 6.2))
    hoop(w, c, s, u, r, n, 11, thick, (col, col, W.BLUE), 0.0, turn)
    v = np.cross(s, u)
    for i in range(spokes):
        a = math.tau * (i + turn) / spokes
        o = u * math.cos(a) + v * math.sin(a)
        w.plate(c + o * (r * 0.52), s, o, (5, 5, r * 0.80), W.BLUE)
    w.plate(c, s, u, (15, 22, 15), A)


def rider(w, t, z, n, wobble=0.0):
    c = run(t, z, 0)
    d, f = W.unit(c), W.unit(F * math.cos(t) - UP * math.sin(t) + S * 0.12 * math.sin(n))
    f = W.unit(f - d * (f @ d))
    s = np.cross(d, f)
    u = W.unit(d + s * wobble)
    s = np.cross(u, f)

    def at(x, y, q=0.0):
        return c + (f * x + u * y + s * q) * K
    col, coat = (C, A, B)[n % 3], (B, C, A)[n % 3]
    w.part = "wheel"
    wheel(w, at(0, 62), s, u, 62 * K, 14, 11, 0.37 * n, col)      # one enormous one
    wheel(w, at(-94, 19), s, u, 17 * K, 6, 9, 0.2 * n, col)       # and one tiny one
    w.part = "frame"
    back = [(2, 131), (-28, 122), (-55, 98), (-74, 66), (-86, 36), (-94, 19)]
    for p, q in zip(back, back[1:]):
        stick(w, at(*p), at(*q), 10, 10, B if col != B else C)
    for m in (-1, 1):
        stick(w, at(0, 62, m * 9), at(5, 134, m * 7), 8, 8, B if col != B else C)
        w.plate(at(10, 141, m * 17), u, s, (8, 8, 30 * K), A)
    w.plate(at(-14, 134), u, f, (18 * K, 7, 26 * K), B)
    w.part = "man"                                                # a stiff collar, and a moustache
    for m in (-1, 1):
        g = 0.37 * n * 2 + (0 if m > 0 else math.pi)
        ped = (17 * math.cos(g), 62 + 17 * math.sin(g))
        knee = ((ped[0] - 6) / 2 + 17, (ped[1] + 138) / 2)
        w.plate(at(ped[0], ped[1], m * 15), u, f, (12 * K, 7, 19 * K), C if coat != C else B)
        stick(w, at(ped[0] - 3, ped[1] + 3, m * 14), at(knee[0], knee[1], m * 13), 9 * K, 9 * K, W.BLUE)
        stick(w, at(knee[0], knee[1], m * 13), at(-12, 141, m * 8), 11 * K, 12 * K, coat)
        stick(w, at(-3, 168, m * 15), at(11, 145, m * 23), 8 * K, 8 * K, coat)
    for h in range(3):
        w.plate(at(-10 + 3 * h, 149 + 13 * h), W.unit(f - u * 0.2), u, ((25, 29, 28)[h] * K, (18, 19, 17)[h] * K, 12.4 * K), coat)
    w.plate(at(0, 186), u, f, (15 * K, 5 * K, 15 * K), W.BLUE)
    w.plate(at(2, 198), f, u, (17 * K, 17 * K, 17 * K), C if coat != C else W.BLUE)
    for m in (-1, 1):
        w.plate(at(12, 195, m * 7), f, W.unit(s * m + u * 0.35), (6 * K, 5 * K, 14 * K), B)
    w.part = "hat"
    w.plate(at(1, 208), u, f, (27 * K, 3.6 * K, 29 * K), B)
    hoop(w, at(1, 216), u, f, 9 * K, 7, 13 * K, 8, (B,))
    w.plate(at(1, 224), u, f, (17 * K, 7, 17 * K), A)


def race(w):
    # going rather well
    for n, (t, z) in enumerate(((0.06, -20), (-0.36, 62), (-0.62, -58), (-1.12, 14), (-1.62, -50), (-2.1, 40), (-2.62, -24), (-3.2, 46), (-3.75, -40), (-4.3, 24), (-4.86, -46))):
        rider(w, t, z, n, 0.10 * math.sin(2.2 * n))
    t = 0.72                                                      # except for him
    c = run(t, 34, 0)
    d, f = W.unit(c), W.unit(F * math.cos(t) - UP * math.sin(t))
    s = np.cross(d, f)
    w.part = "wheel"
    wheel(w, c + d * 26, W.unit(d + s * 0.25), f, 62 * K, 14, 11, 0.3, C)
    wheel(w, c + d * 26 - f * 158 - s * 20, W.unit(d + s * 0.1), f, 17 * K, 6, 9, 0.3, C)
    p = c + f * 178 - s * 16 + d * 96
    e = W.unit(p)
    person(w, p, W.unit(turned(e, f) - e * 0.5), -e, A, B, (2.6, 2.8), 1.35)
    w.part = "hat"
    w.plate(p + e * 70 + f * 50, W.unit(e + f), s, (46, 7, 46), B)
    hoop(w, p + e * 84 + f * 64, W.unit(e + f), s, 15, 7, 22, 8, (B,))


def band(w):
    # until somebody falls off
    d = W.unit(run(0.42, 330))
    f = turned(d, -S)
    s = np.cross(d, f)
    c = d * (R - 4)
    w.part = "stand"
    hoop(w, c + d * 14, d, f, 74, 12, 34, 11, (C, W.BLUE))
    for i in range(5):
        w.plate(c + d * 34 + s * (i - 2) * 29, d, f, (27, 9, (96, 132, 144, 132, 96)[i]), W.BLUE)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        o = f * math.cos(a) + s * math.sin(a)
        stick(w, c + o * 72 + d * 36, c + o * 72 + d * 156, 9, 9, A)
    for h in range(4):
        hoop(w, c + d * (166 + 21 * h), d, f, 78 - 21 * h, 12 - 2 * h, 34, 9, (B, C) if h % 2 else (C, B), 0.95, 0.5 * (h % 2))
    w.plate(c + d * 252, d, f, (19, 22, 19), A)
    for i in range(6):
        a = math.tau * i / 6
        o = f * math.cos(a) + s * math.sin(a)
        e = c + o * 46 + d * 40
        person(w, e, d, f, B, B, (1.7, 1.7), 0.74)
        w.part = "brass"
        for j in range(3):
            w.plate(e + f * (24 + 11 * j) + d * (52 + 5 * j), f, d, ((8, 13, 25)[j], 10, (8, 13, 25)[j]), A)


def town(w):
    for m in (-1, 1):
        for i in range(24):
            t = math.tau * (i + 0.5 * (m > 0)) / 24
            if m > 0 and abs(t - 0.42) < 0.30:
                continue
            c = run(t, m * (330 + 20 * math.sin(2.4 * i)), -6)
            d = W.unit(c)
            f = turned(d, -S * m)
            s = np.cross(d, f)
            many, col = 2 + (i * 3 + m) % 3, (C, W.BLUE, B, C, W.BLUE)[(i + (m > 0) * 2) % 5]
            for h in range(many):
                w.part = "house"
                w.plate(c + d * (28 + 54 * h), f, d, (84, 11, 51), col)
                for q in (-1, 1):
                    if h % 2 == 0:
                        w.plate(c + d * (54 + 54 * h) + s * q * 42 - f * 34, s, d, (56, 10, 104), col)
                    w.part = "window"
                    w.plate(c + d * (30 + 54 * h) + s * q * 20 + f * 9, f, d, (19, 7, 31), A)
                    w.part = "house"
            w.part = "roof"
            for j in range(3):
                w.plate(c + d * (54 * many + 14 + 21 * j), f, s, (20, 11, 84 - 26 * j), B if col != B else C)
    for i in range(44):
        t, m = math.tau * (i + 0.3) / 44, 1 if i % 2 else -1
        c = run(t, m * (168 + 14 * math.sin(2 * i)), -2)
        d = W.unit(c)
        person(w, c, d, turned(d, -S * m), (B, C, A)[i % 3], (B, A, B, C)[i % 4], ((2.6, 0.4), (0.4, 0.4), (1.6, 1.6), (2.4, 2.7))[i % 4], 0.68)
        if i % 4 == 0:
            w.part = "rail"
            for j in range(3):
                e = run(t + 0.045 + 0.075 * j, m * 142, 0)
                q = W.unit(e)
                w.plate(e + q * 26, np.cross(q, F) if abs(q @ F) < 0.9 else S, W.unit(F * math.cos(t) - UP * math.sin(t)), (8, 7, 34), W.BLUE)
                w.plate(e + q * 12, S, q, (8, 8, 26), W.BLUE)


def country(w):
    def paint(d, i, h):
        z = abs(math.asin(max(-1.0, min(1.0, d @ S)))) * R
        if z < 140:
            return ("street", W.BLUE if (i + 2 * h) % 4 else A, False, 0)
        return ("square", (W.BLUE, C, W.BLUE, A)[(i // 2 + h) % 4], (i + 2 * h) % 3 == 0 and z > 400, 0)
    ground(w, rise, 45, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    race(w)
    band(w)
    town(w)
    country(w)
    core(w)
    air.fill(w, "bicycle", "flags", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="wheel")
    land.first(w, "man", "hat", "brass", "frame", "wheel", "rail", "stand", "window", "roof", "house", "street", "square", "core")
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
    "whole": look(F * 700 + S * 420 + UP * 800, UP * 640, 104, UP),
    "front": look(run(0.50, -70, 110), run(0.0, 0, 190), 104, UP),
    "side": look(UP * (R + 180) - S * 300 + F * 10, UP * (R + 170), 104, UP),
    "band": look(run(0.05, 90, 190), run(0.42, 330, 110), 104, UP),
    "low": look(run(-0.9, 30, 40), run(-0.35, 20, 190), 104, W.unit(run(-0.9))),
    "far": look(-F * 760 - S * 640 + UP * 460, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Pennyfarthings", "membrane": "Nineintheair", "cytoplasm": ("Fanfare", "even"), "sky": "Leavingtown"}
FLORA = [
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Time", 2), ("Corythosaurus", "Space", 2), ("Parasaurolophus", "Charge", 2), ("Toucan", "Mass", 4), ("Carnotaurus", "Time", 2))]
HIVES = []
