"""Round felt houses on a great plain, being taken down and moved to where the grass is.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "weliveovertherenow"
SEED = 4204
NAME = "We Live Over There Now"
DESCRIPTION = "Round felt houses on a great plain, being taken down and moved to where the grass is. The walls are wooden lattice that folds up like a gate, the roof is a wheel with poles stuck in it, and it takes an hour. One is up with smoke coming out, one is only its bones, and one is on a camel, going away with the door on top."
ORIGIN = {
    "maker": "some sticks that fold up, and a sheep",
    "today": "grass, that is always somewhere else",
    "needs": "an hour",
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


def rise(d):
    return R - 4 + 34 * math.sin(3.1 * d @ F + 1) * math.cos(2.7 * d @ S) + 22 * math.sin(5 * d @ UP + 3 * d @ S)


def house(w, d, k, state, f=None):
    # 3 is a house. 2 has its coat half on. 1 is only the bones. 0 is where it was
    f = turned(d, S if f is None else f)
    s = np.cross(d, f)
    c = d * (rise(d) + 3)

    def at(a, r, y):
        return c + (f * math.cos(a) + s * math.sin(a)) * r * k + d * y * k
    w.part = "floor"
    hoop(w, c + d * 2, d, f, 62 * k, 14, 7, 25 * k, (C,) if state else (B, W.BLUE))
    if state == 0:
        hoop(w, c + d * 2, d, f, 34 * k, 8, 7, 22 * k, (W.BLUE, B))
        return
    w.part = "pole"
    for i in range(18):                                           # a wall that folds up like a gate
        a, b = math.tau * (i + 0.5) / 18, math.tau * (i + 1.5) / 18
        if 1 <= i < 17:
            stick(w, at(a, 74, 5), at(b, 74, 60), 6 * k, 6 * k, C)
            stick(w, at(b, 69, 5), at(a, 69, 60), 6 * k, 6 * k, C)
    for i in range(16):                                           # sticks, all stuck in one wheel
        a = math.tau * (i + 0.5) / 16
        stick(w, at(a, 71, 64), at(a, 21, 101), 6 * k, 6 * k, C)
    w.part = "wheel"
    hoop(w, c + d * 105 * k, d, f, 19 * k, 9, 10 * k, 9 * k, (B,))
    w.part = "door"
    w.plate(at(0, 80, 32), f, d, (34 * k, 9 * k, 58 * k), B)
    for m in (-1, 1):
        w.plate(at(0, 81, 33) + s * m * 23 * k, f, d, (8 * k, 13 * k, 64 * k), A)
    w.plate(at(0, 81, 68), f, s, (8 * k, 13 * k, 58 * k), A)
    if state == 1:
        return
    w.part = "coat"
    for h in range(2):
        for i in range(15):
            a = math.tau * (i + 1) / 16
            if state == 2 and i > 7:
                continue
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(at(a, 86, 17 + 30 * h), o, np.cross(d, o), (28 * k, 8 * k, 32 * k), W.BLUE if h == 0 else (A if i % 2 else W.BLUE))
    for h, (r, y, q) in enumerate(((73, 74, 31), (47, 93, 29), (24, 110, 20))):
        n = (14, 10, 6)[h]
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            if state == 2 and a > 3.4:
                continue
            o = f * math.cos(a) + s * math.sin(a)
            w.plate(at(a, r, y), W.unit(d + o * 0.72), np.cross(d, o), (q * k, 8 * k, math.tau * r / n * 0.93 * k), (W.BLUE, A, W.BLUE)[h] if i % 3 else W.BLUE)
    if state == 3:                                                # somebody is making tea
        w.part = "smoke"
        for i in range(7):
            w.plate(at(1 + 0.6 * i, 7 + 5 * i, 135 + 21 * i), W.unit(d + f * math.sin(i)), s, ((15 + 4 * i), 9, (15 + 4 * i)), W.BLUE)


def camel(w, d, f, k, load):
    # it has carried a house before. It is not impressed
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (rise(d) + 92 * k)
    w.part = "camel"
    for i in range(4):
        hoop(w, c + f * (39 - 26 * i) * k, f, d, (25, 30, 30, 23)[i] * k, 7, 24 * k, 10, (C, C, W.BLUE) if i % 2 else (C,))
    for x in (17, -20):
        for i in range(3):
            w.plate(c + f * x * k + d * (34 + 13 * i) * k, d, f, ((27 - 7 * i) * k, 12 * k, (29 - 8 * i) * k), C)
    for x in (-37, 37):
        for m in (-1, 1):
            q = 9 * math.sin(x + m)
            stick(w, c + (f * x + s * m * 14 - d * 20) * k, c + (f * (x + q) + s * m * 14 - d * 90) * k, 11 * k, 11 * k, C)
            w.plate(c + (f * (x + q + 4) + s * m * 14 - d * 91) * k, d, f, (17 * k, 6, 22 * k), B)
    p = [(50, 2), (72, -8), (91, 8), (98, 37), (99, 62)]
    for a, b in zip(p, p[1:]):
        stick(w, c + (f * a[0] + d * a[1]) * k, c + (f * b[0] + d * b[1]) * k, 19 * k, 19 * k, C)
    w.plate(c + (f * 112 + d * 70) * k, d, f, (18 * k, 18 * k, 40 * k), C)
    w.plate(c + (f * 125 + d * 60) * k, d, f, (15 * k, 7 * k, 25 * k), W.BLUE)
    for m in (-1, 1):
        w.plate(c + (f * 97 + s * m * 9 + d * 84) * k, f, d, (7 * k, 6, 14 * k), A)
    w.part = "load"
    if load == 0:                                                 # the door
        w.plate(c + d * 76 * k, d, f, (54 * k, 9, 92 * k), B)
        hoop(w, c + d * 90 * k, d, f, 27 * k, 10, 10, 9, (A,))
    for m in (-1, 1):
        if load == 1:                                             # the walls, folded
            for i in range(6):
                w.plate(c + (s * m * 45 + f * (i - 2.5) * 13 + d * 6) * k, s * m, W.unit(d + f * 0.3 * (-1) ** i), (6 * k, 7, 74 * k), A)
        elif load == 2:                                           # and the coat, rolled up
            hoop(w, c + (s * m * 52 + d * 9) * k, f, d, 20 * k, 7, 88 * k, 9, (W.BLUE, A))
        else:
            w.plate(c + (s * m * 44 + d * 2) * k, s * m, f, (42 * k, 21 * k, 60 * k), B)


def path(t):
    return UP * math.cos(t) + W.unit(F + S * 0.22 * math.sin(2 * t)) * math.sin(t)


def removal(w):
    house(w, UP, 2.35, 2, S + F * 0.6)                            # everybody's grandmother is still in this one
    d, f = UP, turned(UP, S + F * 0.6)
    s = np.cross(d, f)
    top = UP * (rise(UP) + 3)
    w.part = "coat"
    for i in range(6):                                            # they are pulling its coat off
        for j in range(5):
            q = top - s * (190 + 40 * i) + f * (j - 2) * 46 + d * (150 - 26 * i + 9 * math.sin(1.4 * j + i))
            w.plate(q, W.unit(d - s * 0.55 + f * 0.2 * math.sin(j)), f, (45, 8, 43), A if (i + j) % 2 else W.BLUE)
    for i in range(4):
        e = W.unit(top - s * 455 + f * (i - 1.5) * 74)
        person(w, e * (rise(e) + 2), e, turned(e, -s), (B, A, C, B)[i], (A, C, B, C)[i], (1.9, 1.9), 0.7)
    for i in range(3):
        e = W.unit(top + f * (245 + 20 * i) + s * (i - 1) * 90)
        person(w, e * (rise(e) + 2), e, turned(e, -f), (C, B, A)[i], (B, A, C)[i], ((0.4, 0.9), (2.7, 0.4), (0.3, 0.3))[i], (0.7, 0.62, 0.45)[i])


def going(w):
    for i in range(11):
        t = 0.98 + 0.262 * i
        camel(w, path(t), path(t + 0.02) - path(t), 0.92 + 0.12 * math.sin(2 * i), i % 4)
    for i in range(5):
        t = 1.09 + 0.524 * i
        d = W.unit(path(t) + np.cross(path(t), F) * 0.17)
        person(w, d * (rise(d) + 2), d, turned(d, path(t + 0.02) - path(t)), (B, A)[i % 2], (C, B, A)[i % 3], (0.3, 1.3), 0.62)
    w.part = "rope"
    for i in range(10):
        a, b = path(0.98 + 0.262 * i - 0.02), path(0.98 + 0.262 * (i + 1) + 0.17)
        for j in range(3):
            p, q = (W.unit(a + (b - a) * (j + z) / 3) for z in (0.03, 0.97))
            stick(w, p * (rise(p) + 88), q * (rise(q) + 88), 5, 5, W.BLUE)


def village(w):
    for a, r, k, n in ((1.35, 0.98, 1.0, 3), (2.15, 0.9, 1.15, 1), (2.95, 1.0, 0.95, 0), (3.75, 0.92, 1.1, 3), (4.55, 1.02, 1.0, 2), (5.3, 0.93, 1.05, 0), (2.55, 1.42, 1.0, 3), (4.1, 1.45, 1.05, 1)):
        house(w, spot(a, r), k, n)
    for x, z, k, n in ((-0.24, 0.42, 1.1, 3), (-0.2, -0.45, 1.05, 3), (0.42, 0.12, 1.0, 1), (0.36, -0.5, 1.0, 2)):
        house(w, W.unit(-UP + F * x + S * z), k, n)               # over there


def sheep(w):
    w.part = "sheep"
    for n in range(26):
        a = 1.0 + 0.41 * n
        d = spot(a % math.tau, 1.72 + 0.13 * math.sin(2.7 * n))
        if abs(d @ S) < 0.24 and d @ F > 0:
            continue
        f = turned(d, np.cross(d, UP))
        c = d * (rise(d) + 27)
        w.plate(c, d, f, (24, 24, 34), W.BLUE)
        w.plate(c + f * 23 + d * 7, d, f, (12, 14, 13), B)
        for m in (-1, 1):
            w.plate(c + f * m * 11 - d * 18, f, d, (17, 6, 15), B)


def country(w):
    def paint(d, i, h):
        t = math.atan2(d @ F, d @ UP)
        if t > 0.8 and abs(d @ S - 0.22 * math.sin(2 * t) * math.sin(t)) < 0.085:
            return ("grass", C if (i + h) % 3 else W.BLUE, False, 0)
        old = d @ UP > -0.2
        return ("grass", (C if math.sin(4 * d @ F + 3 * d @ S) > 0.6 else W.BLUE if (i // 2 + h) % 3 == 0 else B) if old else (A if (i + h) % 3 else W.BLUE), (i + 2 * h) % 5 == 0, 0)
    ground(w, rise, 45, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    removal(w)
    going(w)
    village(w)
    sheep(w)
    country(w)
    core(w)
    air.fill(w, "sheep", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="pot")
    land.first(w, "man", "door", "wheel", "load", "rope", "camel", "pole", "coat", "sheep", "smoke", "floor", "grass", "core")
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
    "whole": look(F * 760 + S * 330 + UP * 520, UP * 260 + F * 120, 104, UP),
    "coat": look(UP * 700 + F * 330 - S * 120, UP * 590 + S * 60, 104, UP),
    "camels": look(W.unit(path(1.35) + S * 0.62) * 760, path(1.85) * 520, 104, path(1.3)),
    "inside": look(UP * 545 + S * 90 + F * 60, UP * 640 - S * 160, 104, UP),
    "low": look(spot(1.75, 1.15) * 590, spot(2.4, 0.8) * 570, 104, UP),
    "far": look(-F * 900 + S * 480 + UP * 480, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Marquees", "membrane": "Mindthepiano", "cytoplasm": ("Tracks", "streams"), "sky": "Tipis"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OakSprig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ladybird", "Mass", 5), ("Wasp", "Space", 4), ("Gallus", "Charge", 4), ("Equus", "Time", 2), ("Squirrel", "Mass", 3))]
HIVES = []
