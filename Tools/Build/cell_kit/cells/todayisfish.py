"""Two hundred thousand lunches going across a city, and every one of them gets to the right desk.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "todayisfish"
SEED = 4211
NAME = "Today Is Fish"
DESCRIPTION = "Two hundred thousand lunches going across a city, and every one of them gets to the right desk. They were cooked at home, and they go in a tin with three floors, on a bicycle, then a train, then on somebody's head. Nobody writes an address. There is a dab of paint on the lid, and four people each know what one bit of it means. They get one wrong about every two months."
ORIGIN = {
    "maker": "two hundred thousand kitchens",
    "today": "five thousand people in white hats",
    "needs": "one o'clock",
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


def tin(w, c, u, f, k, n, open_=False):
    # rice, and then something, and then something else
    s = np.cross(u, f)
    w.part = "tin"
    for h in range(3):
        w.plate(c + u * (11 + 19 * h) * k, u, f, ((30, 32, 30)[h] * k, 17 * k, (30, 32, 30)[h] * k), W.BLUE if h != 1 else (A, B, C)[n % 3])
    w.part = "code"
    w.plate(c + u * (61 * k + 2), u, W.unit(f + s), (17 * k, 7, 17 * k), (C, A, B, A, C)[n % 5])
    if k > 0.9:
        for m in (-1, 1):
            w.plate(c + (u * 34 + s * m * 19) * k, s, u, (6 * k, 5, 66 * k), W.BLUE)
        w.plate(c + u * 71 * k, u, s, (7 * k, 6, 38 * k), W.BLUE)


def carrier(w):
    # excuse me. Excuse me
    K = 2.9
    u, f = UP, F
    s = S
    c = UP * (R - 2)

    def at(x, z, y):
        return c + (f * x + s * z + u * y) * K
    w.part = "leg"
    for m, (a, b) in ((-1, ((14, 27), (32, 3))), (1, ((-4, 26), (-27, 9)))):
        stick(w, at(0, m * 8, 52), at(a[0], m * 8, a[1]), 13 * K, 14 * K, W.BLUE)
        stick(w, at(a[0], m * 8, a[1]), at(b[0], m * 8, b[1]), 10 * K, 11 * K, W.BLUE)
        w.plate(at(b[0] + 5, m * 8, b[1] - 1), W.unit(u + f * (0 if m < 0 else 0.7)), W.unit(f - u * (0 if m < 0 else 0.7)), (9 * K, 4 * K, 19 * K), C)
    w.part = "shirt"
    for h in range(4):
        hoop(w, at(1.5 * h, 0, 52 + 9.5 * h), W.unit(u + f * 0.12), f, (12, 12.5, 14, 13)[h] * K, 11, 9.3 * K, 10, (W.BLUE, B, W.BLUE) if h % 2 else (B, W.BLUE, B), 0.0, 0.5 * (h % 2), 0.68 if False else 1.0)
    w.part = "face"
    hoop(w, at(7, 0, 99), u, f, 8.5 * K, 8, 13 * K, 10, (C,), 0.1)
    w.plate(at(16.5, 0, 98), f, u, (4 * K, 4 * K, 6 * K), C)
    for m in (-1, 1):
        w.plate(at(15, m * 3.6, 101), f, u, (2.6 * K, 8, 2.8 * K), B)
        w.plate(at(16.3, m * 3.2, 94), f, s, (2.6 * K, 8, 5 * K), B)
    w.part = "hat"
    hoop(w, at(7, 0, 110), u, f, 9.5 * K, 9, 7 * K, 10, (A,), 0.2)
    w.plate(at(7, 0, 114), u, f, (17 * K, 9, 17 * K), A)
    w.part = "arm"
    for m in (-1, 1):
        stick(w, at(4, m * 15, 84), at(9, m * 34, 93), 7 * K, 7 * K, B)
        stick(w, at(9, m * 34, 93), at(9, m * 27, 117), 6 * K, 6 * K, C)
    # a tray as long as a car, and there are forty of them on it
    w.part = "tray"
    for i in range(3):
        for j in range(6):
            w.plate(at(7 + (i - 1) * 14, (j - 2.5) * 16, 119.5), u, s, (13.5 * K, 3 * K, 15.6 * K), C)
    for m in (-1, 1):
        for j in range(6):
            w.plate(at(7 + m * 21.5, (j - 2.5) * 16, 123), f, s, (9 * K, 8, 15.6 * K), B)
        w.plate(at(7, m * 48.5, 123), s, f, (9 * K, 8, 43 * K), B)
    n = 0
    for i in range(3):
        for j in range(7):
            n += 1
            tin(w, at(7 + (i - 1) * 13.4, (j - 3) * 13.2, 121.5), u, f, 1.04, n * 2 + i)


def sorting(w):
    # four people know what it means, and each of them knows one bit
    n = 0
    for i in range(-5, 6):
        for j in range(-4, 5):
            x, z = 26 + 62 * i, 62 * j
            if abs(x) < 118 and abs(z) < 60 or math.hypot(x, z) > 330 or i % 3 == 1:
                continue
            d = W.unit(UP * R + F * x + S * z)
            n += 1
            tin(w, d * (R - 1), d, turned(d, F + S * 0.15 * math.sin(n)), 0.92, n)
    for i in range(12):
        a = math.tau * i / 12 + 0.2
        d = spot(a, 0.36 + 0.24 * (i % 2))
        person(w, d * (R + 1), d, turned(d, UP + 0.5 * np.cross(d, UP)), W.BLUE, A, ((1.2, 0.8), (0.5, 0.5), (2.3, 1.0))[i % 3], 0.80)


def bicycles(w):
    # going round one way
    for i in range(17):
        t = 0.95 + (math.tau - 1.9) * i / 16
        c = run(t, -8 + 26 * math.sin(2.1 * i), 0)
        d, f = W.unit(c), W.unit(F * math.cos(t) - UP * math.sin(t))
        s = np.cross(d, f)
        w.part = "bicycle"
        for x in (-42, 42):
            hoop(w, c + f * x + d * 26, s, d, 23, 9, 7, 7, (C,), 0.0)
        stick(w, c - f * 38 + d * 28, c + f * 30 + d * 62, 8, 8, C)
        stick(w, c + f * 42 + d * 26, c + f * 32 + d * 82, 8, 8, C)
        w.plate(c + f * 28 + d * 84, d, s, (8, 7, 46), B)
        person(w, c + d * 22 - f * 10, d, f, W.BLUE, A, (1.3, 1.3), 1.0)
        for m in (-1, 1):
            for j in range(3):
                tin(w, c - f * (58 - 0 * j) + s * m * 32 + f * (j - 1) * 25 + d * 20, d, f, 0.72, i + 3 * j + (m > 0))


def train(w):
    # and the other way, with the doors open
    def way(t):
        return W.unit(UP * math.cos(t) * 0.55 + S * math.sin(t) + F * math.cos(t) * -0.83)
    n = 15
    for i in range(44):
        t = math.tau * (i + 0.5) / 44
        d, v = way(t), W.unit(way(t + 0.01) - way(t - 0.01))
        if d @ UP > 0.62:
            continue
        w.part = "track"
        for m in (-1, 1):
            w.plate(d * (R + 3) + np.cross(d, v) * m * 23, d, v, (8, 9, 63), W.BLUE)
        w.plate(d * R, d, np.cross(d, v), (15, 9, 82), B)
    for i in range(n):
        t = math.pi * 0.62 + 0.252 * i
        d, v = way(t), W.unit(way(t + 0.01) - way(t - 0.01))
        if d @ UP > 0.45 or abs(math.asin(max(-1.0, min(1.0, d @ S)))) < 0.16:
            continue
        s = np.cross(d, v)
        c = d * (R + 10)
        w.part = "train"
        for m in (-1, 1):
            for x in (-39, 0, 39):
                w.plate(c + v * x + s * m * 35 + d * 26, s, v, (34, 8, 36 if x else 26), A if x else C)
                if x:
                    w.plate(c + v * x + s * m * 35 + d * 62, s, v, (30, 7, 9), W.BLUE)
            w.plate(c + s * m * 35 + d * 82, s, v, (13, 8, 114), A)
            w.plate(c + s * m * 22 + d * 96, W.unit(d + s * m * 0.5), v, (30, 8, 114), W.BLUE)
            person(w, c + v * 12 + s * m * 27 + d * 8, d, s * m, (B, C, B)[i % 3], A, (0.6, 1.9), 0.56)
        w.plate(c + d * 7, d, v, (66, 9, 114), B)
        for x in (-34, -4, 26):
            tin(w, c + v * x + d * 11, d, v, 0.62, i + x)


def city(w):
    # somebody's kitchen, and somebody's desk
    k = 0
    for n in range(400):
        z = 1 - 2 * ((n * 0.7549) % 1.0)
        a = math.tau * ((n * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.62 or abs(math.asin(max(-1.0, min(1.0, d @ S)))) < 0.20:
            continue
        nrm = W.unit(np.cross(UP * 0.55 - F * 0.83, S))
        if abs(d @ nrm) < 0.17 or any(d @ q > math.cos(0.33) for q in PUT):
            continue
        PUT.append(d)
        k += 1
        f = turned(d, S)
        s = np.cross(d, f)
        c = d * (R - 5)
        many = 3 + k % 4
        for h in range(many):
            w.part = "block"
            for i in range(4):
                o = (f, s, -f, -s)[i]
                w.plate(c + d * (25 + 49 * h) + o * 37, o, d, (62, 10, 46), (B, C, W.BLUE)[(k + (h == many - 1)) % 3])
                w.part = "window"
                w.plate(c + d * (27 + 49 * h) + o * 45, o, d, (36, 7, 24), A if (h + i + k) % 2 else W.BLUE)
                w.part = "block"
            if k % 2:                                             # do not forget your lunch
                w.plate(c + d * (6 + 49 * h) + f * 56, d, s, (28, 7, 60), C)
                if h == many - 2:
                    person(w, c + d * (10 + 49 * h) + f * 56, d, f, C, B, (1.7, 2.5), 0.45)
                    tin(w, c + d * (22 + 49 * h) + f * 82, d, f, 0.5, k)
        w.plate(c + d * (5 + 49 * many), d, f, (80, 9, 80), W.BLUE)
        if k % 3 == 0:
            hoop(w, c + d * (28 + 49 * many), d, f, 18, 7, 34, 8, (B,))


PUT = []


def streets(w):
    PUT.clear()

    def paint(d, i, h):
        z = abs(math.asin(max(-1.0, min(1.0, d @ S))))
        if z < 0.12 or d @ UP > 0.72:
            return ("street", W.BLUE, False, 0)
        return ("street", (C, W.BLUE, B, W.BLUE)[(i // 2 + 2 * (h // 2)) % 4], (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 45, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    carrier(w)
    sorting(w)
    bicycles(w)
    train(w)
    streets(w)
    city(w)
    core(w)
    air.fill(w, "pot", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="fish")
    land.first(w, "man", "face", "hat", "arm", "code", "tin", "tray", "shirt", "leg", "bicycle", "window", "train", "track", "block", "street", "core")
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
    "whole": look(F * 780 + S * 420 + UP * 800, UP * 640, 104, UP),
    "man": look(UP * 700 + F * 430 - S * 150, UP * 740, 104, UP),
    "tray": look(UP * 930 - F * 170 + S * 190, UP * 830 + F * 20, 104, UP),
    "among": look(W.unit(UP * R - F * 250 + S * 110) * 520, UP * 640, 104, UP),
    "low": look(run(1.75, -60, 90), run(2.35, 10, 60), 104, W.unit(run(1.75))),
    "far": look(-F * 820 + S * 560 + UP * 420, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Luggage", "membrane": "Comicpage", "cytoplasm": ("Supper", "streams"), "sky": "Thatisabigone"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Time", 4), ("Cockroach", "Time", 4), ("Myrmecobius", "Space", 4), ("Raphus", "Charge", 4), ("Mouse", "Mass", 4))]
HIVES = []
