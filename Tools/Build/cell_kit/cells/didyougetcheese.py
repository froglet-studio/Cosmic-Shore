"""Eleven men having their lunch on a beam, with their feet hanging down over a city that is still being built.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "didyougetcheese"
SEED = 4228
NAME = "Did You Get Cheese Again"
DESCRIPTION = "Eleven men having their lunch on a beam, with their feet hanging down over a city that is still being built. It is the sixty-ninth floor. There is no sixty-eighth yet, only the edges of it. One of them has dropped a crust and they are all watching it go. The crane has stopped for half an hour. Down there it is a street, with hats going along it, and in a minute one of the hats is going to look up."
ORIGIN = {
    "maker": "a city that was in a hurry",
    "today": "a beam, and a tin box",
    "needs": "half an hour",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.22], [0.95, 0.00, 0.31])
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


HIGH = 452.0


def rise(d):
    return R - 2


def sitter(w, c, u, f, n, k):
    # with his feet hanging down
    s = np.cross(u, f)

    def at(x, z, y):
        return c + (f * x + s * z + u * y) * k
    hue, trim = (C, B, A, W.BLUE, B, C, A, B, C, W.BLUE, A)[n % 11], (B, W.BLUE, C, B, A, W.BLUE, B, C, A, C, W.BLUE)[n % 11]
    w.part = "man"
    for m in (-1, 1):
        g = 0.25 * math.sin(2.3 * n + m)
        w.plate(at(19, m * 9, 5), u, f, (13 * k, 12 * k, 32 * k), W.BLUE)
        w.plate(at(36 + 14 * g, m * 9, -15), W.unit(f - u * g), W.unit(-u - f * g), (11 * k, 11 * k, 34 * k), W.BLUE)
        w.part = "boot"
        w.plate(at(43 + 30 * g, m * 9, -35), u, f, (12 * k, 9 * k, 24 * k), trim if trim is not W.BLUE else C)
        w.part = "man"
    lean = 0.22 * math.sin(1.7 * n)
    w.plate(at(2, 0, 28), W.unit(f - u * 0.2), W.unit(u + f * 0.2 + s * lean), (32 * k, 18 * k, 36 * k), hue)
    w.part = "head"
    h = at(12, 36 * lean, 60)
    look = W.unit(f * 0.8 + s * (0.8 if n % 3 == 0 else -0.8 if n % 3 == 1 else 0.0) - u * (0.7 if n in (4, 5, 6) else 0.0))
    w.plate(h, look, W.unit(u - look * (look @ u)), (17 * k, 17 * k, 18 * k), W.BLUE)
    w.part = "cap"
    w.plate(h + u * 12 * k + look * 4 * k, u, W.unit(look - u * (look @ u)), (20 * k, 6 * k, 27 * k), trim)
    for m in (-1, 1):
        w.part = "man"
        e = at(5, m * 21, 38)
        g = at(28, m * (7 if n % 2 else 13), 32 if m > 0 or n % 3 else 50)
        stick(w, e, g, 9 * k, 9 * k, hue)
    w.part = "lunch"                                              # it is cheese again
    w.plate(at(33, 0, 36), W.unit(u + f * 0.5), s, (12 * k, 7 * k, 21 * k), A if n % 2 else C)
    if n % 3 == 1:
        w.plate(at(2, 31, 8), f, s, (15 * k, 13 * k, 17 * k), A)


def beam(w):
    c = UP * (R + HIGH)
    w.part = "beam"
    for i in range(15):
        x = (i - 7) * 48
        for h in (-13, 13):
            w.plate(c + F * x + UP * (h - 24) + S * 0, UP, F, (38, 7, 46), C)
        w.plate(c + F * x - UP * 24, S, F, (18, 8, 46), W.BLUE if i % 2 else C)
    for n in range(11):
        sitter(w, c + F * (n - 5) * 58 - UP * 6 + S * 4, UP, S, n, 1.18)
    w.part = "crumb"                                              # and there it goes
    for j in range(5):
        w.plate(c + F * (6 + 4 * j) + S * (58 + 13 * j) - UP * (70 + 52 * j + 8 * j * j), W.unit(UP + F * math.sin(2 * j)), W.unit(S + F * math.cos(2 * j)), (12 - j, 7, 14 - j), A)


def frame_(w):
    # the edges of it
    for x in (-300, -100, 100, 300):
        for z in (-46, -236):
            top = R + HIGH - 38
            foot = math.sqrt(R * R - x * x - z * z)
            n = round((top - foot) / 74)
            for h in range(n):
                y = foot + (top - foot) * (h + 0.5) / n
                w.part = "column"
                w.plate(F * x + S * z + UP * y, S, UP, (17, 17, (top - foot) / n * 0.97), C if (h + (z < -100)) % 2 else B)
    for h in range(5):
        y = R + HIGH - 42 - 84 * h
        for z in (-46, -236):
            for i in range(12):
                x = (i - 5.5) * 50
                if math.hypot(x, z, y) < R + 16:
                    continue
                w.part = "joist"
                w.plate(F * x + S * z + UP * y, UP, F, (15, 13, 49), B if h % 2 else C)
        for x in (-300, -100, 100, 300):
            for i in range(4):
                z = -46 - 47.5 * (i + 0.5)
                if math.hypot(x, z, y) < R + 16:
                    continue
                w.part = "joist"
                w.plate(F * x + S * z + UP * y, UP, S, (13, 12, 46), W.BLUE)
        if h >= 2:
            for i in range(12):
                for j in range(4):
                    if (i * 5 + j * 3 + h) % 7 == 0:
                        continue
                    x, z = (i - 5.5) * 50, -46 - 47.5 * (j + 0.5)
                    if math.hypot(x, z, y) < R + 26:
                        continue
                    w.part = "floor"
                    w.plate(F * x + S * z + UP * (y + 11), UP, F, (45, 7, 48), W.BLUE if h != 3 else B)
    # the crane is having its half hour as well
    b = F * -210 - S * 330
    foot = math.sqrt(R * R - 210 * 210 - 330 * 330)
    for h in range(11):
        y = foot + 56 * (h + 0.5)
        w.part = "crane"
        for m in (-1, 1):
            w.plate(b + UP * y + F * m * 15, F, UP, (8, 8, 54), A)
            w.plate(b + UP * y + S * m * 15, S, W.unit(UP + F * 0.5 * (-1) ** h), (7, 7, 50), A)
    top = b + UP * (foot + 56 * 11 + 8)
    v = W.unit(F * 0.55 + S * 0.83)
    for i in range(-3, 9):
        p = top + v * (i * 50)
        if np.linalg.norm(p) > 1130:
            continue
        w.part = "crane"
        w.plate(p, UP, v, (17, 8, 48), A if i % 2 else W.BLUE)
        w.plate(p + UP * 20, W.unit(np.cross(v, UP)), W.unit(v + UP * 0.6 * (-1) ** i), (6, 6, 50), A)
    w.plate(top - v * 150 - UP * 24, v, UP, (44, 34, 44), B)


def town(w):
    n = 0
    for i in range(120):
        z = 1 - 2 * (i + 0.5) / 120
        a = 2.399963 * i + 0.3
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        p = d * R
        if z > 0 and abs(p @ F) < 370 and -390 < p @ S < 60:
            continue
        n += 1
        f = turned(d, F + UP * 0.02)
        s = np.cross(d, f)
        many = 2 + (i * 7) % 6
        if z > 0.3:
            many = min(many, 3)
        hue = (B, W.BLUE, C, W.BLUE, A)[i % 5]
        y, a1 = 0.0, 74.0
        for h in range(many):
            tall = 50
            a1 = 74.0 - 15 * (h > many * 0.45) - 17 * (h > many * 0.78)
            w.part = "tower"
            for m in (-1, 1):
                w.plate(d * (R + 6 + y + tall / 2) + f * m * a1 / 2, f, d, (a1 - 10, 8, tall * 0.96), hue)
                w.plate(d * (R + 6 + y + tall / 2) + s * m * a1 / 2, s, d, (a1 - 10, 8, tall * 0.96), hue if h % 2 else W.BLUE)
            if (i + h) % 2 == 0:
                w.part = "window"
                w.plate(d * (R + 6 + y + tall / 2) + f * (a1 / 2 + 7), f, d, (10, 6, tall * 0.7), A if hue != A else C)
            y += tall
        w.part = "roof"
        w.plate(d * (R + 8 + y), d, f, (a1, 8, a1), hue if hue != W.BLUE else B)
        if i % 4 == 1:
            w.plate(d * (R + 40 + y), f, d, (12, 12, 58), C if hue != C else B)
        elif i % 4 == 3:
            hoop(w, d * (R + 34 + y), d, f, 15, 6, 34, 7, (B if hue != B else C,))
            w.plate(d * (R + 57 + y), d, f, (34, 9, 34), A)
    for i in range(70):                                           # hats
        a = 2.399963 * i
        r = 0.05 + 0.78 * math.sqrt((i + 0.5) / 70)
        d = spot(a, r)
        if (d * R) @ S < 20 or any(True for _ in ()):
            continue
        w.part = "hat"
        up = 1 if i != 9 else 0
        w.plate(d * (R + 22), f if False else turned(d, F), d, (15, 13, 24), (B, W.BLUE)[i % 2])
        w.plate(d * (R + 40), d, turned(d, F), (27, 6, 27), (A, C, B)[i % 3])
        w.plate(d * (R + 48), d, turned(d, F), (15, 10, 15), (A, C, B)[i % 3])

    def paint(d, i, h):
        return ("street", W.BLUE if (i // 2 + h) % 4 else B, (i + 2 * h) % 3 == 0 and d @ UP < 0.5, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    beam(w)
    frame_(w)
    town(w)
    core(w)
    air.fill(w, "cheese", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "lunch", "cap", "head", "boot", "man", "crumb", "beam", "joist", "column", "floor", "crane", "hat", "window", "roof", "tower", "street", "core")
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
    "whole": look(F * 420 + S * 960 + UP * 420, UP * 600, 104, UP),
    "along": look(UP * (R + HIGH + 80) - F * 430 + S * 100, UP * (R + HIGH) + F * 80, 104, UP),
    "down": look(UP * (R + HIGH + 190) - S * 90 + F * 20, UP * (R + 60) + S * 170, 104, S),
    "inside": look(UP * (R + 318) - F * 420 - S * 180, UP * (R + 330) + F * 160 - S * 120, 104, UP),
    "street": look(spot(1.5, 0.52) * (R + 70), UP * (R + HIGH), 104, UP),
    "far": look(-F * 860 - S * 620 + UP * 260, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Giantskitchen", "cytoplasm": ("Crumbs", "layers"), "sky": "Downtown"}
FLORA = [
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Charge", 4), ("Cockroach", "Time", 4), ("Myrmecobius", "Space", 4), ("Mouse", "Mass", 3), ("Meleagris", "Mass", 4))]
HIVES = []
