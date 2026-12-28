"""A line of new trees right across a whole country, to stop the sand from coming any further.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "oneholeeach"
SEED = 4268
NAME = "It Is Only a Stick at the Moment"
DESCRIPTION = "A line of new trees right across a whole country, to stop the sand from coming any further. Each one goes in a half moon with a little wall on the low side, so that if it ever rains the water has got to stop and think about it. There are eleven countries doing it and they are going to meet in the middle. You do not get to sit under it. That is for whoever comes along later. A goat ate the first four hundred. So now there is a boy whose whole job is the goat."
ORIGIN = {
    "maker": "eleven countries that had had enough of the sand",
    "today": "a stick, and a small wall",
    "needs": "a boy to look after the goat",
}
G0 = 456.0
H = W.frame([0.26, 0.92, 0.30], [0.92, 0.16, 0.36])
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


def L(t, q, h=0.0):
    # round the world at t, and q of the way over to one side
    return ((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)) * (R + h)


def along(t):
    return F * math.cos(t) - UP * math.sin(t)


def side(d):
    t = math.atan2(d @ F, d @ UP)
    return math.asin(max(-1.0, min(1.0, d @ S))), t


def rise(d):
    x, t = side(d)
    if x < -0.44:                                                 # the sand, which would like to come further
        k = min(1.0, (-0.44 - x) / 0.22)
        y = (x * 4.6 + 0.9 * math.sin(3 * t) + 0.4 * math.sin(7 * t)) % 1.0
        return R + 3 + k * 78 * (y / 0.74 if y < 0.74 else (1 - y) / 0.26)
    if x > 0.52:
        return R + 3 + 24 * min(1.0, (x - 0.52) * 4) * (1 + math.sin(5 * x + 4 * t))
    return R + 3


def moon(w, d, f, k, i, grown):
    # the water has got to stop and think about it
    s = np.cross(d, f)
    c = d * (R + 4)
    w.part = "moon"
    for j in range(7):
        g = -1.35 + 0.45 * j
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(c + o * 47 * k + d * 9 * k, W.unit(d + o * 0.35), np.cross(d, o), (17 * k, 15 * k, 22 * k), C)
    w.part = "stick"
    v = W.unit(d + s * 0.08 * math.sin(i))
    w.plate(c + v * 36 * k, s, v, (6 * k, 6 * k, 62 * k), B)
    w.part = "leaf"
    n = 3 + 3 * grown
    for j in range(n):
        g = 2.399963 * j + i
        o = f * math.cos(g) + s * math.sin(g)
        u = W.unit(o + d * 0.7)
        w.plate(c + v * (38 + 42 * j / n) * k + o * 15 * k, np.cross(u, np.cross(d, o)), u, ((13 + 3 * grown) * k, 5 * k, (23 + 5 * grown) * k), A)


def line(w):
    n = 40
    for i in range(n):
        for j in range(6):
            t = math.tau * (i + 0.5 * (j % 2)) / n
            q = -0.34 + 0.142 * j
            g = min(t, math.tau - t)
            if g < 0.36 and abs(q) < 0.42:
                continue
            d = W.unit(L(t, q))
            if (i * 6 + j) % 17 == 5:                             # still a hole
                f = turned(d, S)
                person(w, W.unit(d * R - f * 22) * (R + 4), d, f, (B, A)[i % 2], C, (1.0, 1.0), 0.82)
                w.part = "spade"
                stick(w, d * (R + 60) + f * 8, d * (R + 6) + f * 34, 6, 6, W.BLUE)
                continue
            moon(w, d, turned(d, -S), 0.80, i + j, 1 if j > 2 else 0)


def goat(w):
    # who ate the first four hundred
    d = W.unit(L(0.0, 0.0))
    f = turned(d, S * 0.9 + F * 0.5)
    s = np.cross(d, f)
    K = 3.0
    c = d * (R + 5)

    def at(x, z, h):
        return c + (f * x + s * z + d * h) * K
    w.part = "horn"
    for m in (-1, 1):
        p, v = at(47, m * 5, 71), W.unit(d + s * m * 0.3)
        for j in range(5):
            w.plate(p + v * 6 * K, W.unit(np.cross(v, s)), v, ((8 - j) * K, (8 - j) * K, 12 * K), C)
            p = p + v * 11 * K
            v = W.unit(v - f * 0.42 + s * m * 0.05)
    w.part = "goat"
    w.plate(at(50, 0, 61), W.unit(d + f * 0.5), W.unit(f - d * 0.5), (17 * K, 17 * K, 31 * K), B)
    w.plate(at(56, 0, 43), W.unit(f + d * 0.3), W.unit(-d + f * 0.2), (8 * K, 6 * K, 16 * K), W.BLUE)
    for m in (-1, 1):
        w.plate(at(44, m * 15, 62), W.unit(d + f * 0.4), W.unit(s * m - d * 0.3), (9 * K, 4 * K, 18 * K), B)
        w.plate(at(56, m * 9, 65), s, f, (5 * K, 3 * K, 5 * K), C)
    w.plate(at(32, 0, 56), W.unit(f - d * 0.6), W.unit(d + f * 0.6), (18 * K, 17 * K, 27 * K), B)
    for x in (-24, 0, 20):
        w.plate(at(x, 0, 45), d, f, (30 * K, 29 * K, 23 * K), B if x else W.BLUE)
    for m in (-1, 1):
        for x in (-25, 22):
            w.plate(at(x, m * 9, 21), f, d, (9 * K, 9 * K, 27 * K), W.BLUE)
            w.plate(at(x + 1, m * 9, 4), d, f, (10 * K, 8 * K, 12 * K), B)
    w.plate(at(-40, 0, 56), W.unit(f + d * 0.4), W.unit(d - f * 0.5), (9 * K, 6 * K, 16 * K), B)
    w.part = "eaten"                                              # four hundred and one
    p = at(70, 0, 50)
    stick(w, p - s * 34, p + s * 40 + d * 10, 9, 9, C)
    for j in range(6):
        o = W.unit(s * (1 if j % 2 else 0.6) + d * math.sin(2 * j) + f * math.cos(2 * j))
        w.plate(p + s * (18 + 6 * j) + o * 16, W.unit(np.cross(o, d + 0.1 * f)), o, (17, 6, 27), A)
    e = W.unit(d * R - f * 235 + s * 60)                          # it is his whole job
    person(w, e * (R + 4), e, turned(e, f), A, C, (2.5, 1.5), 1.35)
    stick(w, e * (R + 120) + f * 40, at(30, 0, 58), 5, 5, W.BLUE)


def sand(w):
    n = 0
    for i in range(120):
        z = -0.97 + 1.94 * (i + 0.5) / 120
        a = 2.399963 * i
        d = S * z + (UP * math.cos(a) + F * math.sin(a)) * math.sqrt(1 - z * z)
        x, t = side(d)
        f = turned(d, S * 0.3 + F)
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        if x > 0.62:
            n += 1
            if n % 6 == 0:
                w.part = "hut"
                for h in range(2):
                    hoop(w, c + d * (22 + 34 * h), d, f, 35, 9, 32, 8, (W.BLUE,), 0.0)
                for h in range(3):
                    hoop(w, c + d * (80 + 23 * h), d, f, 38 - 14 * h, 9 - 2 * h, 30, 8, (C,), 0.75)
            else:
                w.part = "tree"                                   # somebody planted these as well
                w.plate(c + d * 40, f, d, (16, 16, 78), B)
                for h in range(2):
                    hoop(w, c + d * (92 + 24 * h), d, f, 52 - 26 * h, 9 - 2 * h, 42, 11, (A,), 0.35 + 0.4 * h)
        elif x < -0.75 and i % 4 == 0:
            w.part = "camel"
            k = 0.95
            for g in (-24, 24):
                w.plate(c + (f * g + d * 66) * k, d, f, (32 * k, 34 * k, 46 * k), A)
            w.plate(c + d * 92 * k, f, d, (26 * k, 28 * k, 28 * k), C)
            stick(w, c + (f * 46 + d * 66) * k, c + (f * 78 + d * 112) * k, 14 * k, 14 * k, A)
            w.plate(c + (f * 92 + d * 114) * k, d, f, (15 * k, 14 * k, 30 * k), A)
            for m in (-1, 1):
                for g in (-34, 34):
                    w.plate(c + (f * g + s * m * 10 + d * 24) * k, f, d, (9 * k, 9 * k, 46 * k), A)


def desert(w):
    def paint(d, i, h):
        x, t = side(d)
        if x < -0.44:
            return ("dune", C if rise(d) > R + 46 else B, (i + 2 * h) % 2 == 0 and x < -0.6, 0)
        if x < 0.52:
            return ("line", W.BLUE, False, 0)
        return ("grass", A if (i + h) % 2 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    goat(w)
    line(w)
    sand(w)
    desert(w)
    core(w)
    air.fill(w, "tree", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "horn", "eaten", "goat", "hat", "man", "spade", "moon", "stick", "leaf", "camel", "hut", "tree", "dune", "line", "grass", "core")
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
    "whole": look(S * 420 + F * 460 + UP * 1010, UP * 520, 104, UP),
    "goat": look(L(0.52, 0.34, 210), L(0.02, 0.06, 130), 104, W.unit(L(0.25, 0.2))),
    "line": look(L(1.75, 0.02, 120), L(1.22, 0.0, 30), 104, W.unit(L(1.5, 0))),
    "dunes": look(L(2.2, -0.36, 150), L(1.9, -0.85, 60), 104, W.unit(L(2.0, -0.6))),
    "side": look(-S * 760 + UP * 760 + F * 200, UP * 380, 104, UP),
    "far": look(-F * 940 + S * 200 + UP * 420, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Camels", "membrane": "Palmgrove", "cytoplasm": ("Carpentry", "streams"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Cabbage", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "MermaidCup", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Time", 4), ("Heterocentrotus", "Space", 4), ("Thunnus", "Charge", 4), ("Harlequin", "Mass", 4), ("Delphinapterus", "Time", 2))]
HIVES = []
