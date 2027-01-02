"""A cold wet floor at five in the morning, covered in rows of fish as long as cars, and a man on a box shouting numbers.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "heboughtabigone"
SEED = 4229
NAME = "He Only Scratched His Ear"
DESCRIPTION = "A cold wet floor at five in the morning, covered in rows of fish as long as cars, and a man on a box shouting numbers. Every fish has a red number painted on it and a small piece cut out of its tail, so that you can look inside with a torch. Nobody says anything, they only hold up some fingers. It takes four seconds a fish. A man at the side had an itch, and now he owns three hundred kilos of tuna, and he came on a bicycle."
ORIGIN = {
    "maker": "a harbour that gets up at three",
    "today": "ice, and a loud voice",
    "needs": "somebody to hold up a finger",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.93, 0.05, 0.34])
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


def G(x, z):
    return spot(math.atan2(z, x), math.hypot(x, z) / R)


def rise(d):
    if d @ UP > -0.12:
        return R - 2
    return R - 14 + 9 * math.sin(8 * d @ F + 5 * d @ S)


def tuna(w, c, d, f, k, n, number=1):
    # look inside with a torch
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "tuna"
    for i in range(6):
        x = 62 - 25 * i
        r = (11, 20, 24, 23, 17, 9)[i]
        for m in (-1, 1):
            w.plate(at(x, m * r * 0.62, 20 + r * 0.42), W.unit(s * m * 0.8 + d * 0.75 + f * (0.5, 0.2, 0, -0.1, -0.35, -0.5)[i]), f, (r * 1.15 * k, 7 * k, 25 * k), (B, A)[n % 2] if i % 5 else W.BLUE)
        w.plate(at(x, 0, 20 - r * 0.55), d, f, (r * 1.3 * k, 6 * k, 25 * k), W.BLUE)
    w.part = "fin"
    for m in (-1, 1):
        w.plate(at(-6, m * 27, 16), W.unit(d + s * m * 0.4), W.unit(s * m - f * 0.9), (10 * k, 5 * k, 30 * k), W.BLUE)
    w.plate(at(8, 0, 49), s, W.unit(d - f * 0.8), (13 * k, 5 * k, 27 * k), C)
    for j in range(4):
        w.plate(at(-22 - 13 * j, 0, 42 - 5 * j), s, W.unit(d - f * 0.7), (6 * k, 5 * k, 11 * k), C)
    w.part = "cut"
    w.plate(at(-76, 0, 18), f, d, (17 * k, 5 * k, 17 * k), C)
    w.plate(at(-91, 11, 5), d, f, (17 * k, 6 * k, 17 * k), C)
    if number:
        w.part = "number"
        w.plate(at(28, 11, 45), W.unit(d + s * 0.7), f, (21 * k, 5 * k, 7 * k), C)
        w.plate(at(15, 11, 45), W.unit(d + s * 0.7), f, (13 * k, 5 * k, 7 * k), C)


def floor_(w):
    n = 0
    for j in range(-6, 7):
        for i in range(-3, 4):
            x, z = i * 172 + 30 * (j % 2), j * 74
            r = math.hypot(x, z)
            if r > 640 or r < 88 or abs(x) < 50 and j in (-1, 0, 1):
                continue
            n += 1
            d = G(x, z)
            tuna(w, d * (R + 9), d, turned(d, F), 0.98, (j // 1) % 2, 1)
            if n % 3 == 0:                                        # hm
                p = G(x - 116, z + 8)
                g = turned(p, F)
                w.part = "buyer"
                e = p * (R + 6)
                hue = (C, A, B)[n % 9 // 3]
                w.plate(e + p * 20, W.unit(p + g * 0.4), g, (27, 24, 34), W.BLUE)
                w.plate(e + p * 42 + g * 9, W.unit(g + p * 0.6), W.unit(p - g * 0.6), (29, 17, 32), hue)
                w.plate(e + p * 58 + g * 28, g, p, (16, 16, 16), W.BLUE)
                w.plate(e + p * 69 + g * 29, p, g, (20, 7, 26), hue)
                w.part = "torch"
                stick(w, e + p * 42 + g * 26, e + p * 28 + g * 50, 8, 8, A)


def bidding(w):
    # a man on a box
    c = UP * (R + 6)
    w.part = "box"
    for h in range(2):
        for o, g in ((F, S), (-F, S), (S, F), (-S, F)):
            w.plate(c + o * (34 - 5 * h) + UP * (17 + 33 * h), o, g, (31, 8, 62 - 10 * h), B if h else C)
        w.plate(c + UP * (35 + 33 * h), UP, F, (62 - 10 * h, 7, 62 - 10 * h), W.BLUE)
    person(w, c + UP * 73, UP, W.unit(F + S * 0.4), C, B, (2.7, 1.5), 1.5)
    for i in range(3):                                            # that is a number, if you know
        w.part = "torch"
        w.plate(c + UP * (73 + 176) - np.cross(UP, W.unit(F + S * 0.4)) * (-52 + 11 * i), W.unit(F + S * 0.4), UP, (7, 6, 24), A)
    for i in range(20):
        a = math.tau * i / 20
        q = i % 2
        d = G(math.cos(a) * (118 + 44 * q), math.sin(a) * (118 + 44 * q))
        f = turned(d, UP)
        owner = i == 5
        person(w, d * (R + 5), d, f, C if owner else (B, W.BLUE, A)[i % 3], (A, B, W.BLUE)[i % 3], (2.3, 0.4) if owner else ((2.7, 0.4), (0.4, 0.4), (1.4, 0.4), (0.5, 2.6))[i % 4], 0.86)
        if owner:                                                 # and he came on this
            p = W.unit(d * R + f * -58)
            g = np.cross(p, f)
            w.part = "bicycle"
            for x in (-30, 30):
                hoop(w, p * (R + 28) + g * x, f, p, 20, 7, 6, 7, (C,))
            for u, v in (((-30, 24), (-8, 56)), ((-8, 54), (24, 56)), ((-2, 24), (24, 54)), ((30, 26), (22, 74))):
                stick(w, p * (R + u[1] + 4) + g * u[0], p * (R + v[1] + 4) + g * v[0], 7, 7, A)


def hall(w):
    for i in range(9):
        t = (i - 4) * 0.27
        o, g = F * math.cos(t) - UP * math.sin(t), UP * math.cos(t) + F * math.sin(t)
        for j in range(17):
            a = math.pi * (j - 8) / 17 * 1.16
            r = R + 262
            p = g * math.cos(a) + S * math.sin(a)
            v = S * math.cos(a) - g * math.sin(a)
            w.part = "rib"
            w.plate(p * r, p, v, (16, 15, r * math.pi * 1.16 / 17 * 0.97), B if i % 2 else C)
            if j % 4 == 2 and i % 2 == 0:
                w.part = "lamp"
                w.plate(p * (r - 34), v, p, (6, 6, 50), W.BLUE)
                hoop(w, p * (r - 74), p, v, 18, 6, 22, 7, (A,), 0.7)
            if i < 8 and (j + i) % 4 == 1:
                q = g * math.cos(a) + S * math.sin(a)
                g2 = UP * math.cos(t + 0.135) + F * math.sin(t + 0.135)
                m = g2 * math.cos(a) + S * math.sin(a)
                w.part = "glass"
                w.plate(m * (r + 4), m, o, (104, 6, 168), W.BLUE)


def harbour(w):
    for i in range(13):
        t = math.tau * i / 13
        d = W.unit(-UP * (0.36 + 0.42 * (i % 3) / 2 * 1.6) + F * math.cos(t) + S * math.sin(t)) if i % 3 else W.unit(-UP * 0.34 + F * math.cos(t) + S * math.sin(t))
        f = turned(d, np.cross(d, UP) + UP * 0.2 * (-1) ** i)
        s = np.cross(d, f)
        c = d * (R - 4)
        hue, trim = ((C, B), (A, C), (B, A))[i % 3]
        w.part = "boat"
        for x in range(6):
            r = (24, 31, 33, 30, 21, 8)[x]
            for m in (-1, 1):
                w.plate(c + f * (x - 2.5) * 37 + s * m * r + d * (22 + 3 * max(0, x - 3) ** 2), W.unit(s * m - d * 0.3 + f * 0.18 * max(0, x - 2)), W.unit(f - s * m * 0.18 * max(0, x - 2)), (40, 9, 36), hue)
            if x < 5:
                w.plate(c + f * (x - 2.5) * 37 + d * 30, d, f, (r * 1.7, 7, 35), W.BLUE)
        for m in (-1, 1):
            w.plate(c - f * 42 + s * m * 21 + d * 58, s, f, (42, 8, 46), trim)
            w.plate(c - f * (42 + 24 * m) + d * 58, f, s, (42, 8, 34), trim)
        w.plate(c - f * 42 + d * 83, d, f, (54, 8, 60), hue)
        w.part = "mast"
        stick(w, c + f * 18 + d * 34, c + f * 18 + d * 158, 8, 8, W.BLUE)
        stick(w, c + f * 18 + d * 60, c + f * 86 + d * 142, 7, 7, trim)
        w.part = "lamp"
        w.plate(c + f * 18 + d * 166, d, f, (17, 16, 17), A)
    for i in range(48):                                           # ice
        t = math.tau * i / 48
        d = W.unit(-UP * 0.03 + F * math.cos(t) + S * math.sin(t))
        f = turned(d, UP)
        if i % 6 == 5:
            continue
        w.part = "crate"
        many = 1 + (i * 5) % 3
        for h in range(many):
            for m in (-1, 1):
                w.plate(d * (R + 20 + 33 * h) + f * m * 21, f, np.cross(d, f), (29, 8, 50), (C, B, W.BLUE)[(i + h) % 3])
        w.plate(d * (R + 18 + 33 * many), d, f, (34, 13, 46), W.BLUE)

    def paint(d, i, h):
        if d @ UP > -0.12:
            return ("wet", W.BLUE if (i + h) % 6 else A, False, 0)
        return ("sea", (W.BLUE, B, W.BLUE)[(i // 2 + h) % 3], (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bidding(w)
    floor_(w)
    hall(w)
    harbour(w)
    core(w)
    air.fill(w, "fish", "shoal", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="crab")
    land.first(w, "man", "torch", "bicycle", "box", "number", "cut", "fin", "buyer", "tuna", "lamp", "rib", "glass", "mast", "boat", "crate", "wet", "sea", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 760, UP * 520, 104, UP),
    "rows": look(G(-420, 37) * (R + 120), G(60, 0) * (R + 90), 104, UP),
    "box": look(G(190, 70) * (R + 190), UP * (R + 130), 104, UP),
    "fish": look(G(250, 200) * (R + 78), G(120, 74) * (R + 20), 104, G(250, 200)),
    "harbour": look(-UP * 760 + F * 420, -UP * 420, 104, F),
    "far": look(-F * 960 + S * 260 + UP * 200, UP * 160, 104, UP),
}
PARTS = {"nucleus": "Koi", "membrane": "Kelpforest", "cytoplasm": ("Thaw", "even"), "sky": "Pantry"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MantisShrimp", "Mass", 4), ("Lybia", "Time", 4), ("Chimaera", "Charge", 4), ("EagleRay", "Space", 2), ("Velociraptor", "Time", 2))]
HIVES = []
