"""Elephants being painted for the party, and it takes six people the whole of the day to do one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shedoesnotlikeyellow"
SEED = 4263
NAME = "She Does Not Care for the Yellow"
DESCRIPTION = "Elephants being painted for the party, and it takes six people the whole of the day to do one. They do the ears first, with flowers, and then vines down the trunk, and rings on the toes. It is chalk and it does not hurt, but it tickles behind the knee. She keeps wiping her eyebrow with her nose and they have to begin it again. By tonight there will be sixty of them walking through the town in a row with lamps on. The oldest one goes first, because she knows where to stop for sugar cane."
ORIGIN = {
    "maker": "a party, and somebody very large to go to it",
    "today": "chalk, and a ladder",
    "needs": "sugar cane at the right moment",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.26], [0.93, 0.12, 0.34])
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


def bend(t):
    return 0.16 * math.sin(2 * t) + 0.07 * math.sin(5 * t)


def side(d):
    t = math.atan2(d @ F, d @ UP)
    return math.asin(max(-1.0, min(1.0, d @ S))) - bend(t), t


def rise(d):
    return R + 2


def way(t, q=0.0):
    d = W.unit(L(t, bend(t) + q))
    e = W.unit(L(t + 0.01, bend(t + 0.01) + q))
    return d, turned(d, e - d)


def elephant(w, c, d, f, K, i, done=1.0, lamp=True):
    # flowers on the ears, vines down the trunk, rings on the toes
    s = np.cross(d, f)

    def at(x, z, h):
        return c + (f * x + s * z + d * h) * K
    trim = (C, A)[i % 2]
    w.part = "tusk"
    for m in (-1, 1):
        w.plate(at(80, m * 13, 66), s, W.unit(f + d * 0.45), (6 * K, 6 * K, 28 * K), W.BLUE)
    w.part = "paint"
    if done > 0.5:
        for m in (-1, 1):
            for j in range(5):                                    # a flower on her side
                g = math.tau * j / 5 + 0.3
                w.plate(at(-12 + 15 * math.cos(g), m * 28.5, 78 + 15 * math.sin(g)), s, f * math.cos(g) + d * math.sin(g), (10 * K, 5 * K, 14 * K), trim)
            w.plate(at(-12, m * 28.5, 78), s, d, (10 * K, 5 * K, 10 * K), W.BLUE)
        w.plate(at(82, 0, 98), W.unit(f + d * 0.2), d, (13 * K, 5 * K, 25 * K), trim)
        for x in (-32, 8):
            w.plate(at(x, 0, 109), d, s, (15 * K, 5 * K, 40 * K), trim if done > 0.8 else A)
    w.part = "elephant"
    for x in (-32, 0, 32):
        w.plate(at(x, 0, 78 + (5 if x == 0 else 0)), d, f, ((46, 50, 44)[(x + 32) // 32] * K, 50 * K, 31 * K), B)
    w.plate(at(62, 0, 96), W.unit(f + d * 0.2), d, (36 * K, 30 * K, 42 * K), B)
    for m in (-1, 1):
        for x, g in ((-34, 0.25 * m * (-1) ** i), (30, -0.25 * m * (-1) ** i)):
            v = W.unit(-d + f * g)
            w.plate(at(x, m * 15, 50) + v * 14 * K, s, v, (19 * K, 20 * K, 46 * K), B)
            w.part = "toe"
            w.plate(at(x, m * 15, 50) + v * 42 * K, d, f, (22 * K, 8 * K, 23 * K), trim)
            w.part = "elephant"
        w.part = "ear"
        n = W.unit(f + s * m * 0.45)
        w.plate(at(56, m * 38, 98), n, d, (34 * K, 6 * K, 46 * K), trim if done > 0.3 else W.BLUE)
        w.plate(at(62, m * 39, 98), n, d, (17 * K, 5 * K, 24 * K), B)
        w.part = "elephant"
    p, v = at(80, 0, 84), -d
    for j in range(7):
        g = 0.05 * j * j * (0.55 + 0.25 * math.sin(i))
        v = W.unit(-d * math.cos(g) + f * math.sin(g) + f * 0.25)
        z = (17 - 1.5 * j) * K
        w.plate(p + v * 6 * K, np.cross(v, s), v, (z, z, 12 * K), trim if done > 0.6 and j % 2 else B)
        p = p + v * 12.5 * K
    w.plate(at(-54, 0, 74), W.unit(f + d * 0.2), W.unit(-d - f * 0.2), (6 * K, 6 * K, 42 * K), B)
    if lamp:
        w.part = "lamp"
        w.plate(at(-10, 0, 124), d, f, (40 * K, 14 * K, 34 * K), trim)
        for m in (-1, 1):
            for x in (-24, 6):
                w.plate(at(x, m * 14, 148), f, d, (5 * K, 5 * K, 34 * K), W.BLUE)
        w.plate(at(-10, 0, 172), d, f, (46 * K, 9 * K, 44 * K), C)
        w.plate(at(-10, 0, 188), d, f, (22 * K, 14 * K, 22 * K), A)


def painting(w):
    # it takes six people the whole of the day to do one
    d = UP
    f = turned(d, F)
    s = np.cross(d, f)
    c = d * (R + 5)
    elephant(w, c, d, f, 2.5, 1, 0.7, False)
    for i, (x, z, h) in enumerate(((60, 190, 0), (-50, 170, 0), (170, 118, 0), (170, -118, 0), (-20, -170, 0), (-170, -60, 0))):
        o = f * x + s * z
        u = W.unit(d * R + o)
        person(w, u * (R + 4), u, turned(u, -o), (A, C)[i % 2], (C, W.BLUE)[i % 2], (1.4, 2.4), 1.1)
        w.part = "pot"
        e = W.unit(d * R + o * 1.22)
        hoop(w, e * (R + 18), e, turned(e, f), 13, 7, 22, 7, ((C, A, B)[i % 3],), 0.2)
    for m in (-1, 1):
        w.part = "ladder"
        for g in (-1, 1):
            stick(w, c + f * (-20 + 17 * g) + s * m * 150, c + f * (-20 + 17 * g) + s * m * 78 + d * 230, 8, 8, C)
        for j in range(7):
            k = (j + 1) / 8
            w.plate(c + f * -20 + s * m * (150 - 72 * k) + d * 230 * k, d, f, (8, 7, 30), C)
    person(w, c + d * 262 - f * 30, d, f, A, C, (0.5, 1.8), 1.0)


def row(w):
    for i in range(17):                                           # sixty of them, in a row
        t = 0.62 + (math.tau - 1.18) * i / 16
        d, f = way(t)
        elephant(w, d * (R + 5), d, f, (0.86, 0.74, 0.8)[i % 3] if i else 1.05, i, 1.0, i % 3 != 2)
        if i % 2 == 0:
            s = np.cross(d, f)
            person(w, W.unit(d * R + s * 74 + f * 20) * (R + 4), W.unit(d * R + s * 74), f, A, C, (0.5, 2.5), 0.9)


def town(w):
    n = 46
    for i in range(n):
        t = math.tau * (i // 2 + 0.5 + 0.25 * (i % 2)) / (n // 2)
        m = 1 if i % 2 else -1
        d = W.unit(L(t, bend(t) + m * (0.50 + 0.05 * math.sin(4 * i))))
        f = turned(d, -S * m)
        s = np.cross(d, f)
        c = d * (R + 2)
        tall = 2 + (i * 3) % 3
        for h in range(tall):
            w.part = "house"
            for g in (-1, 1):
                w.plate(c + s * g * 40 + d * (32 + 62 * h), f, d, (24, 62, 57), W.BLUE if h % 2 else B)
            w.plate(c + d * (6 + 62 * h), d, s, (72, 9, 122), W.BLUE)
            w.part = "arch"
            for g in (-1, 1):
                w.plate(c + f * 26 + s * g * 14 + d * (50 + 62 * h), f, W.unit(d - s * g * 0.8), (9, 6, 30), C)
            if (i + h) % 3 == 0:
                person(w, c + d * (12 + 62 * h) + f * 24, d, f, (A, C, B)[h % 3], C, (2.4, 2.4), 0.45)
        w.part = "dome"
        top = c + d * (10 + 62 * tall)
        for h in range(3):
            hoop(w, top + d * (14 + 21 * h), d, f, (32, 30, 17)[h], 9, 23, 8, ((C, A, B)[i % 3],), (0.0, 0.35, 0.9)[h])
        w.plate(top + d * 92, f, d, (6, 6, 34), C)
    for i in range(40):                                           # lamps on a string
        t = math.tau * (i + 0.5) / 40
        if min(t, math.tau - t) < 0.5:
            continue
        for j in range(5):
            q = -0.38 + 0.19 * j
            d = W.unit(L(t, bend(t) + q))
            if i % 4 == 0:
                w.part = "string"
                w.plate(d * (R + 232 - 34 * math.cos(q * 4)), d, S, (15, 24, 15), (C, A)[j % 2])


def square(w):
    def paint(d, i, h):
        x, t = side(d)
        if abs(x) < 0.17:
            return ("street", (C if h % 2 else W.BLUE) if abs(x) > 0.11 else W.BLUE, False, 0)
        if abs(x) < 0.62:
            return ("yard", W.BLUE, False, 0)
        return ("garden", C if (i + 2 * h) % 5 == 0 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    painting(w)
    row(w)
    town(w)
    square(w)
    core(w)
    air.fill(w, "flower", "flags", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="crown")
    land.first(w, "tusk", "paint", "toe", "ear", "elephant", "lamp", "pot", "ladder", "man", "arch", "house", "dome", "string", "street", "yard", "garden", "core")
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
    "whole": look(S * 560 + F * 420 + UP * 960, UP * 560, 104, UP),
    "her": look(UP * 700 + F * 430 + S * 210, UP * 620 + F * 40, 104, UP),
    "ladder": look(UP * 850 - F * 260 + S * 250, UP * 610 + F * 60, 104, UP),
    "row": look(L(1.62, bend(1.62) + 0.02, 230), L(1.05, bend(1.05), 80), 104, W.unit(L(1.3, 0))),
    "roofs": look(L(2.6, 0.66, 380), L(2.1, 0.1, 60), 104, W.unit(L(2.3, 0.3))),
    "far": look(-F * 880 + S * 560 + UP * 320, -F * 160 + UP * 120, 104, UP),
}
PARTS = {"nucleus": "Elephants", "membrane": "Popped", "cytoplasm": ("Orchard", "streams"), "sky": "Verylikeher"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Opisthocomus", "Time", 4), ("Velociraptor", "Mass", 2), ("Parasaurolophus", "Charge", 2), ("Lyrebird", "Space", 4), ("Carnotaurus", "Charge", 2))]
HIVES = []
