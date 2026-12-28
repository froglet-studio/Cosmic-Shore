"""Shepherds who live on legs six feet long, because the whole of the country is a puddle.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodycomesdownforlunch"
SEED = 4259
NAME = "He Has Knitted a Sock Since Tuesday"
DESCRIPTION = "Shepherds who live on legs six feet long, because the whole of the country is a puddle. You strap them on when you get up in the morning, sitting on the window sill, and you take them off at night. There is a third one to lean on, so then you are a stool. From up there you can see all of your sheep and all of everybody else's. You can go as fast as a horse. You cannot pick anything up. So they stand there all day, leaning, and knit."
ORIGIN = {
    "maker": "a country that is mostly puddle",
    "today": "wool, and long legs",
    "needs": "a third leg to lean on",
}
G0 = 456.0
H = W.frame([0.92, 0.22, 0.30], [0.10, 0.88, 0.46])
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


def wet(d):
    x, y, z = d @ F, d @ S, d @ UP
    return (math.sin(4.3 * x + 2.7 * y + 0.6) + math.sin(4.9 * y - 3.9 * z + 2.1) + math.sin(5.1 * z + 3.2 * x - 0.4)
            + 0.5 * math.sin(9.1 * x - 8.2 * y + 1.0))


def rise(d):
    return R + (1 if wet(d) > 0.25 else 10)


def shepherd(w, c, d, f, k, legs, hue, hat, step=0.0, knit=True):
    # so then you are a stool
    s = np.cross(d, f)
    seat = c + d * legs * k
    w.part = "stilt"
    for m in (-1, 1):
        foot = c + (s * m * 24 + f * step * m * 60) * k
        stick(w, foot, seat + s * m * 13 * k, 9 * k, 9 * k, C)
        w.plate(seat - d * 34 * k + s * m * 15 * k, d, f, (21 * k, 7 * k, 25 * k), C)
    if not step:
        stick(w, c - f * 74 * k, seat - f * 18 * k + d * 14 * k, 9 * k, 9 * k, C)
    w.part = "shepherd"
    for m in (-1, 1):
        w.plate(seat + (s * m * 12 - d * 12 + f * 2) * k, f, d, (15 * k, 17 * k, 34 * k), W.BLUE)
    w.plate(seat + d * 32 * k, f, d, (40 * k, 24 * k, 48 * k), hue)
    w.plate(seat + d * 14 * k - f * 3 * k, d, f, (48 * k, 12 * k, 34 * k), hue)
    w.part = "face"
    w.plate(seat + d * 72 * k, f, d, (20 * k, 20 * k, 22 * k), W.BLUE)
    w.part = "hat"
    w.plate(seat + d * 87 * k, d, f, (46 * k, 8 * k, 46 * k), hat)
    if knit:
        w.part = "needle"
        for m in (-1, 1):
            stick(w, seat + (d * 46 + s * m * 24) * k, seat + (d * 34 + s * m * 12 + f * 34) * k, 10 * k, 10 * k, hue)
            stick(w, seat + (d * 34 + s * m * 26 + f * 36) * k, seat + (d * 44 - s * m * 5 + f * 44) * k, 5 * k, 5 * k, W.BLUE)
    return seat


def sheep(w, d, f, k, hue):
    s = np.cross(d, f)
    c = d * (rise(d) + 3)
    w.part = "fleece"
    for x in (-15, 13):
        w.plate(c + (f * x + d * 34) * k, d, f, (38 * k, 32 * k, 26 * k), hue)
    w.part = "sheep"
    w.plate(c + (f * 35 + d * 44) * k, W.unit(d + f * 0.4), W.unit(f - d * 0.4), (15 * k, 14 * k, 21 * k), B)
    for m in (-1, 1):
        for x in (-16, 15):
            w.plate(c + (f * x + s * m * 9 + d * 9) * k, f, d, (7 * k, 7 * k, 17 * k), B)


def tuesday(w):
    d = UP
    f = W.unit(F + S * 0.35)
    k = 1.9
    seat = shepherd(w, d * (R + 5), d, f, k, 175, B, C)
    p = seat + d * 34 * k + f * 48 * k                            # a sock, since Tuesday
    w.part = "sock"
    n = 19
    for i in range(n):
        w.plate(p - d * (12 + 15 * i), f, d, (40, 22, 13), (C, A)[i % 2])
    foot = p - d * (12 + 15 * n)
    for i in range(5):
        w.plate(foot + f * (13 * i - 2) - d * 8, d, f, (40, 26, 11), (C, A)[i % 2])
    w.part = "wool"
    q = W.unit(d * R + f * 215 + np.cross(d, f) * 60)
    c = q * (R + 48)
    for j in range(4):
        g = math.pi * j / 4
        hoop(w, c, W.unit(q * math.cos(g) + f * math.sin(g)), np.cross(q, f), 26 + 4 * j, 10, 17, 7, (C,), 0.0)


def shepherds(w):
    made = [UP]
    for i in range(130):
        z = 0.94 - 1.90 * (i + 0.5) / 130
        a = 2.399963 * i
        d = spot(a, math.acos(max(-1.0, min(1.0, z))))
        if any(d @ e > 0.905 for e in made):
            continue
        made.append(d)
        n = len(made)
        f = turned(d, F * math.cos(n) + S * math.sin(n) + UP * 0.2)
        walk = n % 4 == 0
        shepherd(w, d * (rise(d) + 3), d, f, 0.95, 160 + 22 * (n % 3), (B, A, W.BLUE)[n % 3], (C, C, B)[n % 3], 0.9 if walk else 0.0, not walk)
        s = np.cross(d, f)
        for j in range(7):                                        # and all of everybody else's
            g = 2.399963 * j + n
            r = 0.17 + 0.05 * math.sqrt(j)
            e = W.unit(d + (f * math.cos(g) + s * math.sin(g)) * r)
            if any(e @ m > math.cos(0.13) for m in made if m is not d):
                continue
            sheep(w, e, turned(e, f + s * math.sin(j)), 0.86, C if j == 3 else W.BLUE)


def houses(w):
    n = 0
    for i in range(210):
        z = 0.90 - 1.86 * (i + 0.5) / 210
        a = 2.399963 * i + 1.1
        d = spot(a, math.acos(max(-1.0, min(1.0, z))))
        v = wet(d)
        if v > 0.0:
            continue
        n += 1
        f = turned(d, UP + F * 0.2)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if n % 14 == 3:
            w.part = "house"                                      # sitting on the window sill
            for m in (-1, 1):
                w.plate(c + f * m * 30 + d * 30, f, s, (58, 9, 92), W.BLUE)
                w.plate(c + s * m * 50 + d * 30, s, f, (58, 9, 50), W.BLUE)
                w.plate(c + f * m * 21 + d * 78, W.unit(d + f * m * 0.8), s, (58, 9, 118), B)
        elif n % 2:
            w.part = "reed"
            for j in range(3):
                o = f * math.cos(2.1 * j) + s * math.sin(2.1 * j)
                w.plate(c + o * 13 + d * 26, o, W.unit(d + o * 0.25), (9, 6, 52), A)


def puddle(w):
    def paint(d, i, h):
        v = wet(d)
        if v > 0.25:
            return ("puddle", A if v > 0.55 else W.BLUE, False, 0)
        return ("moor", B if v < -1.5 else C if v < -0.7 else W.BLUE, (i + 2 * h) % 2 == 0 and v < 0, 0)
    ground(w, rise, 56, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tuesday(w)
    shepherds(w)
    houses(w)
    puddle(w)
    core(w)
    air.fill(w, "sheep", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="tree")
    land.first(w, "face", "hat", "needle", "shepherd", "stilt", "sock", "wool", "fleece", "sheep", "house", "reed", "puddle", "moor", "core")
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
    "whole": look(S * 640 + F * 420 + UP * 940, UP * 580, 104, UP),
    "sock": look(F * 330 + S * 20 + UP * 720, UP * 690 + F * 30, 104, UP),
    "under": look(F * -260 - S * 190 + UP * 560, UP * 850 + F * 60, 104, UP),
    "along": look(spot(1.4, 0.75) * (R + 230), spot(1.4, 1.35) * (R + 110), 104, spot(1.4, 1.0)),
    "above": look(UP * 1140 + F * 60, UP * 480, 104, F),
    "far": look(-F * 900 - S * 420 + UP * 300, UP * 190, 104, UP),
}
PARTS = {"nucleus": "Tuft", "membrane": "Astride", "cytoplasm": ("Reedbed", "even"), "sky": "Rushes"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Frond", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.6},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Quetzal", "Mass", 4), ("LaceBug", "Space", 4), ("Pteridophora", "Time", 4), ("Heron", "Charge", 4), ("Phoenicopterus", "Time", 4))]
HIVES = []
