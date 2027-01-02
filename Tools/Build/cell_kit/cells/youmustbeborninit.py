"""Grown up people running through a village at night with a barrel on their back, and the barrel is on fire.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "youmustbeborninit"
SEED = 4265
NAME = "You Have to Have Been Born Here"
DESCRIPTION = "Grown up people running through a village at night with a barrel on their back, and the barrel is on fire. It is tar. It started a very long time ago and nobody wrote down why. You wear your mother's oven gloves and an old jumper that you did not like. When it gets too hot you give it to your cousin. The barrels get bigger until midnight, and the last one takes three to get it up. Everybody stands in the road, and it just comes at you, so then nobody is standing in the road. It is on the fifth of November unless that is a Sunday."
ORIGIN = {
    "maker": "a very long time ago, and nobody wrote it down",
    "today": "tar, and your mother's oven gloves",
    "needs": "a cousin",
}
G0 = 456.0
H = W.frame([0.94, 0.14, 0.30], [0.10, 0.92, 0.38])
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
    return 0.20 * math.sin(3 * t) + 0.08 * math.sin(4 * t + 1)


def side(d):
    t = math.atan2(d @ F, d @ UP)
    return math.asin(max(-1.0, min(1.0, d @ S))) - bend(t), t


def rise(d):
    x, t = side(d)
    k = min(1.0, max(0.0, (abs(x) - 0.62) / 0.3))
    return R + 2 + k * (30 + 26 * math.sin(4 * d @ S + 3 * t))


def way(t, q=0.0):
    d = W.unit(L(t, bend(t) + q))
    e = W.unit(L(t + 0.01, bend(t + 0.01) + q))
    return d, turned(d, e - d)


def runner(w, d, f, k, i, big=1.0):
    s = np.cross(d, f)
    c = d * (R + 5)
    lean = W.unit(d + f * 0.42)
    g = 1 if i % 2 else -1

    def at(x, z, h):
        return c + (f * x + s * z + d * h) * k
    w.part = "runner"
    for m in (-1, 1):
        q = g * m
        stick(w, at(0, m * 10, 46), at(20 * q + 8, m * 10, 24), 13 * k, 13 * k, B)
        stick(w, at(20 * q + 8, m * 10, 24), at(32 * q - 4, m * 10, 5 + (16 if q < 0 else 0)), 11 * k, 11 * k, B)
        stick(w, at(18, m * 21, 86), at(2, m * 30, 112), 11 * k, 11 * k, B)
        stick(w, at(2, m * 30, 112), at(-14, m * (20 + 12 * big), 112 + 12 * big), 15 * k, 15 * k, A)
    w.plate(at(9, 0, 66), W.unit(f - d * 0.42), lean, (34 * k, 20 * k, 44 * k), B)
    w.plate(at(36, 0, 98), f, d, (19 * k, 19 * k, 20 * k), W.BLUE)
    w.part = "barrel"
    b = at(-16, 0, 108 + 22 * big)
    r = 25 * big * k
    for x in (-1, 0, 1):
        hoop(w, b + s * x * 21 * big * k, s, d, r * (1.1 if x == 0 else 0.98), 9, 20 * big * k, 8 * k, (W.BLUE if x else A,), 0.0)
    w.part = "flame"                                              # and the barrel is on fire
    for m in (-1, 1):
        for j in range(4):
            v = W.unit(s * m * (1.3 - 0.35 * j) - f * (0.4 + 0.5 * j) + d * (0.35 + 0.35 * j))
            z = (30 - 5 * j) * big * k
            w.plate(b + s * m * 34 * big * k + v * (17 + 27 * j) * big * k, np.cross(v, d + 0.01 * f), v, (z, 10 * big * k, 31 * big * k), C)
    for j in range(9):
        p = b + (d * (34 + 6 * j) - f * (26 + 37 * j) + s * 17 * math.sin(2.1 * j + i)) * big * k + d * 1.1 * j * j * k
        z = (36 - 2.8 * j) * big * k
        v = W.unit(-f + d * (0.7 + 0.1 * j) + s * 0.5 * math.sin(1.7 * j))
        w.plate(p, W.unit(np.cross(v, s)), v, (z, z * 0.42, 34 * big * k), C)


def night(w):
    d, f = way(0.0)
    runner(w, d, f, 2.3, 0, 1.35)
    for i in range(13):
        t = 0.62 + (math.tau - 1.16) * i / 12
        d, f = way(t, 0.035 * math.sin(2.7 * i))
        runner(w, d, f, 1.0 + 0.12 * math.sin(i), i, 0.95 + 0.08 * (i % 4))


def crowd(w):
    # so then nobody is standing in the road
    for i in range(150):
        t = math.tau * (i // 2 + 0.25 + 0.5 * (i % 2)) / 75
        m = 1 if i % 2 else -1
        d, f = way(t, m * (0.215 + 0.055 * ((i // 2) % 2)))
        a = 0.6 + 0.3 * math.sin(i)
        person(w, d * (R + 4), d, turned(d, -S * m * a + f * 0.5), (B, A, W.BLUE)[(i // 2) % 3], (A, W.BLUE, B)[(i // 3) % 3], ((2.6, 2.6), (0.5, 0.5), (0.6, 2.4))[(i // 2) % 3], 0.82 if i % 7 else 0.55)


def village(w):
    n = 56
    for i in range(n):
        t = math.tau * (i // 2 + 0.25 + 0.5 * (i % 2)) / (n // 2)
        m = 1 if i % 2 else -1
        d = W.unit(L(t, bend(t) + m * 0.42))
        f = turned(d, -S * m)
        s = np.cross(d, f)
        c = d * (R + 2)
        w.part = "cottage"
        if i % 11 == 5:                                           # the church, looking the other way
            for h in range(4):
                for v, u in ((f, s), (-f, s), (s, f), (-s, f)):
                    w.plate(c + v * 27 + d * (30 + 56 * h), v, d, (45, 8, 52), W.BLUE)
            for h in range(3):
                hoop(w, c + d * (246 + 34 * h), d, f, 26 - 9 * h, 6, 36, 8, (B,), 0.3)
            continue
        for g in (-1, 1):
            w.plate(c + f * g * 27 + d * 32, f, s, (60, 9, 84), W.BLUE)
            w.plate(c + s * g * 46 + d * 32, s, f, (60, 9, 44), W.BLUE)
            w.part = "thatch"
            w.plate(c + f * g * 20 + d * 84, W.unit(d + f * g * 0.95), s, (60, 13, 106), B)
            w.part = "window"
            w.plate(c + f * 34 + s * g * 22 + d * 36, f, d, (18, 6, 24), C)
            w.part = "cottage"
        w.part = "chimney"
        w.plate(c + s * 36 + d * 126, f, d, (17, 17, 46), A)
    k = 0
    for i in range(110):
        z = -0.96 + 1.92 * (i + 0.5) / 110
        a = 2.399963 * i
        d = S * z + (UP * math.cos(a) + F * math.sin(a)) * math.sqrt(1 - z * z)
        x, t = side(d)
        if abs(x) < 0.72:
            continue
        k += 1
        f = turned(d, -S * (1 if x > 0 else -1))
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        if k % 3:
            w.part = "tree"                                       # nothing on it. It is November
            w.plate(c + d * 34, f, d, (13, 13, 66), A)
            for j in range(5):
                g = math.tau * j / 5 + i
                o = f * math.cos(g) + s * math.sin(g)
                y = 50 + 8 * j
                stick(w, c + d * y, c + d * (y + 34) + o * 32, 8, 8, A)
                stick(w, c + d * (y + 34) + o * 32, c + d * (y + 66) + o * 38, 6, 6, A)
        else:
            w.part = "hedge"
            for j in range(3):
                w.plate(c + s * (54 * j - 54) + d * 15, f, s, (28, 20, 50), A)
    for i, (z, a) in enumerate(((0.985, 0.0), (-0.985, 0.0))):    # one big fire on each hill
        d = W.unit(S * z + F * 0.1)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        w.part = "flame"
        for h in range(5):
            r = 64 - 12 * h
            m = 9 - h
            for j in range(m):
                g = math.tau * (j + 0.5 * h) / m
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + o * r + d * (28 + 42 * h), W.unit(o + d * 0.3), W.unit(d - o * 0.25), (math.tau * r / m * 0.7, 11, 50), C)


def road(w):
    def paint(d, i, h):
        x, t = side(d)
        if abs(x) < 0.175:
            return ("road", C if math.sin(13 * t + 5 * x) > 0.55 else W.BLUE, False, 0)
        if abs(x) < 0.62:
            return ("green", W.BLUE, False, 0)
        return ("field", B if (math.floor(t * 4) + math.floor(abs(x) * 5)) % 3 == 0 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    night(w)
    crowd(w)
    village(w)
    road(w)
    core(w)
    air.fill(w, "barrel", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "flame", "barrel", "runner", "hat", "man", "window", "cottage", "thatch", "chimney", "tree", "hedge", "road", "green", "field", "core")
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
    "whole": look(S * 600 + F * 440 + UP * 920, UP * 540, 104, UP),
    "at": look(L(0.72, bend(0.72), 150), L(0.05, bend(0.05), 200), 104, W.unit(L(0.35, 0))),
    "after": look(L(1.05, bend(1.05), 200), L(1.75, bend(1.75), 80), 104, W.unit(L(1.4, 0))),
    "roofs": look(L(2.9, bend(2.9) + 0.55, 330), L(2.5, bend(2.5), 60), 104, W.unit(L(2.7, 0.2))),
    "beside": look(L(-0.34, bend(-0.34) + 0.34, 260), L(0.06, bend(0.06), 210), 104, W.unit(L(-0.1, 0.1))),
    "far": look(-F * 880 + S * 580 + UP * 320, -F * 160 + UP * 120, 104, UP),
}
PARTS = {"nucleus": "Barrels", "membrane": "Firemountain", "cytoplasm": ("Fireworks", "clumps"), "sky": "Bonfires"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Whale", "Space", 2), ("Deinopis", "Charge", 4), ("VampireSquid", "Time", 4), ("Duskbat", "Mass", 4), ("Orthocone", "Charge", 4))]
HIVES = []
