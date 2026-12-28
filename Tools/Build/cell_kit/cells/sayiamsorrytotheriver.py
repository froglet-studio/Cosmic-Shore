"""A river at night with ten thousand little boats made of banana leaf going down it, each with a candle in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sayiamsorrytotheriver"
SEED = 4253
NAME = "You Say Sorry to the River"
DESCRIPTION = "A river at night with ten thousand little boats made of banana leaf going down it, each with a candle in it. You put in a flower and a coin, and a bit of your fingernail if it has been that sort of year. Then you say sorry to the river, for everything that you have put in it since the last time. If the candle goes round the bend and it is still alight then it is all right. There is somebody round the bend with a net and very wet trousers getting the coins."
ORIGIN = {
    "maker": "a year, and everything that went in the water",
    "today": "banana leaf, a flower and a coin",
    "needs": "the full moon in November",
}
G0 = 456.0
H = W.frame([0.94, 0.10, 0.28], [0.10, 0.90, 0.40])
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
    return 0.27 * math.sin(2 * t) + 0.10 * math.sin(5 * t + 1)


def half(t):
    return 0.25 + 0.045 * math.sin(3 * t)


def off(d):
    t = math.atan2(d @ F, d @ UP)
    q = math.asin(max(-1.0, min(1.0, d @ S)))
    return q - bend(t), t


def rise(d):
    x, t = off(d)
    out = abs(x) - half(t)
    if out < 0:
        return R - 2
    return R + 2 + 34 * min(1.0, out / 0.12) + 14 * math.sin(6 * d @ S + 4 * t) * min(1.0, out / 0.5)


def little(w, c, d, f, k, lit, hue):
    # and a bit of your fingernail
    s = np.cross(d, f)
    n = 7 if k < 1.6 else 14
    w.part = "leaf"
    for ring in range(1 if k < 1.6 else 3):
        for j in range(n):
            a = math.tau * (j + 0.5 * ring) / n
            o = f * math.cos(a) + s * math.sin(a)
            v = W.unit(o + d * (0.35 + 0.55 * ring))
            w.plate(c + (o * (31 - 6 * ring) + d * (11 + 9 * ring)) * k, np.cross(v, np.cross(d, o)), v, (math.tau * 24 / n * k * 0.86, 6 if k < 1.6 else 9, 30 * k), hue if (j + ring) % 2 else W.BLUE)
    w.part = "flower"
    w.plate(c + d * 9 * k, d, f, (38 * k, 9 * k, 38 * k), hue)
    w.part = "candle"
    w.plate(c + d * 32 * k, f, d, (9 * k, 9 * k, 38 * k), W.BLUE)
    if lit:
        w.part = "flame"
        w.plate(c + d * 61 * k, f, d, (13 * k, 12 * k, 18 * k), C)
        w.plate(c + d * 76 * k, f, d, (7 * k, 7 * k, 12 * k), C)


def floating(w):
    seen.clear()
    d = W.unit(L(0.0, bend(0.0)))
    little(w, d * (R + 4), d, turned(d, along(0.0)), 3.4, True, B)
    n = 0
    for i in range(520):
        t = -math.pi + math.tau * ((i * 0.618034) % 1.0)
        x = -1 + 2 * ((i * 0.754878) % 1.0)
        q = bend(t) + half(t) * 0.80 * x
        d = W.unit(L(t, q))
        ok = True
        k = 0.92 + 0.42 * ((i * 0.41) % 1.0)
        for p, r in seen:
            if np.linalg.norm(p - d) * R < (r + k) * 44:
                ok = False
                break
        if not ok or n > 118:
            continue
        seen.append((d, k))
        n += 1
        little(w, d * (R + 5 + 2 * math.sin(i)), d, turned(d, along(t)), k, n % 13 != 0, (C, B)[n % 2])


seen = []


def sorry(w):
    for i in range(58):
        t = math.tau * (i // 2 + 0.25 + 0.5 * (i % 2)) / 29
        m = 1 if i % 2 else -1
        q = bend(t) + m * (half(t) + 0.055)
        d = W.unit(L(t, q))
        f = turned(d, -S * m)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        k = 0.92 if i % 5 else 0.6
        w.part = "man"                                            # on both knees
        w.plate(c + (d * 12 - f * 6) * k, d, f, (34 * k, 19 * k, 46 * k), (B, A, C)[i % 3])
        w.plate(c + (d * 40 + f * 2) * k, W.unit(f - d * 0.3), W.unit(d + f * 0.3), (31 * k, 18 * k, 38 * k), W.BLUE)
        w.plate(c + (d * 66 + f * 14) * k, f, d, (17 * k, 17 * k, 18 * k), W.BLUE)
        for g in (-1, 1):
            stick(w, c + (d * 50 + f * 6 + s * g * 15) * k, c + (d * 34 + f * 40 + s * g * 8) * k, 8, 8, W.BLUE)
        if i % 4 == 0:
            little(w, c + (d * 24 + f * 52) * k, d, f, 0.62, True, C)
    t = 2.55                                                      # round the bend
    d = W.unit(L(t, bend(t) - half(t) * 0.55))
    f = turned(d, -along(t))
    s = np.cross(d, f)
    person(w, d * (R - 26), d, f, B, C, (1.5, 1.5), 1.6)
    w.part = "net"
    p = d * (R + 92) + f * 40
    stick(w, p, p + f * 100 - d * 40, 8, 8, W.BLUE)
    hoop(w, p + f * 142 - d * 56, W.unit(d + f * 0.4), s, 34, 10, 18, 6, (A,), 0.3)


def banks(w):
    n = 0
    for i in range(120):
        z = -0.96 + 1.92 * (i + 0.5) / 120
        a = 2.399963 * i
        d = S * z + (UP * math.cos(a) + F * math.sin(a)) * math.sqrt(1 - z * z)
        x, t = off(d)
        out = abs(x) - half(t)
        if out < 0.20:
            continue
        n += 1
        f = turned(d, -S * (1 if x > 0 else -1))
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        if n % 6 == 1:                                            # with the corners turned up
            w.part = "temple"
            for h in range(3):
                r = 48 - 12 * h
                y = 74 * h
                for m in (-1, 1):
                    for g in (-1, 1):
                        w.plate(c + f * m * r * 0.72 + s * g * r * 0.72 + d * (y + 26), f, d, (9, 9, 50), C)
                for j, (o, v) in enumerate(((f, s), (-f, s), (s, f), (-s, f))):
                    w.plate(c + o * r * 0.95 + d * (y + 58), W.unit(d + o * 0.55), v, (34, 8, r * 2.0), B if h % 2 == 0 else W.BLUE)
                    for g in (-1, 1):
                        if j < 2:
                            w.plate(c + o * (r + 15) + v * g * (r + 15) + d * (y + 58), W.unit(d - o * 0.8 - v * g * 0.8), W.unit(o + v * g + d * 1.0), (11, 7, 28), C)
            w.plate(c + d * 246, f, d, (10, 10, 64), C)
        elif n % 2:
            w.part = "palm"
            for h in range(3):
                w.plate(c + d * (24 + 46 * h) + f * 5 * h * h, s, W.unit(d + f * 0.2 * h), (12, 12, 46), B)
            p = c + d * 142 + f * 22
            for j in range(7):
                g = math.tau * j / 7 + i
                o = f * math.cos(g) + s * math.sin(g)
                for y in range(2):
                    v = W.unit(o + d * (0.35 - 0.9 * y))
                    w.plate(p + o * (20 + 32 * y) + d * (8 - 8 * y), np.cross(v, np.cross(d, o)), v, (20 - 5 * y, 7, 36), A)
        else:
            w.part = "lantern"
            w.plate(c + d * 46, f, d, (8, 8, 90), B)
            hoop(w, c + d * 104, d, f, 15, 7, 27, 7, (C, W.BLUE), 0.0)


def water(w):
    def paint(d, i, h):
        x, t = off(d)
        if abs(x) < half(t):
            return ("water", A, False, 0)
        if abs(x) < half(t) + 0.06:
            return ("bank", B, False, 0)
        return ("garden", C if math.floor(3 * t + 40) % 3 == 0 else W.BLUE, (i + 2 * h) % 2 == 0 and abs(x) > half(t) + 0.15, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    floating(w)
    sorry(w)
    banks(w)
    water(w)
    core(w)
    air.fill(w, "candle", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "flame", "candle", "flower", "leaf", "man", "net", "temple", "lantern", "palm", "water", "bank", "garden", "core")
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
    "whole": look(S * 420 + UP * 1000 - F * 260, UP * 480, 104, UP),
    "low": look(L(-0.62, bend(-0.62), 84), L(-0.05, bend(-0.05), 70), 104, W.unit(L(-0.3, 0))),
    "big": look(L(0.42, 0.20, 230), L(0.0, 0.02, 90), 104, W.unit(L(0.2, 0))),
    "net": look(L(2.0, bend(2.0) + 0.1, 170), L(2.6, bend(2.6), 60), 104, W.unit(L(2.3, 0))),
    "temples": look(L(0.7, 0.66, 210), L(1.3, 0.75, 90), 104, W.unit(L(1.0, 0.7))),
    "far": look(-F * 900 + S * 520 + UP * 340, -F * 160 + UP * 120, 104, UP),
}
PARTS = {"nucleus": "Paperlamps", "membrane": "Lampions", "cytoplasm": ("Procession", "even"), "sky": "Windowopen"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("TreeFrog", "Charge", 4), ("Gerris", "Mass", 4), ("Triops", "Space", 4), ("Apalone", "Time", 4), ("Shoebill", "Time", 4))]
HIVES = []
