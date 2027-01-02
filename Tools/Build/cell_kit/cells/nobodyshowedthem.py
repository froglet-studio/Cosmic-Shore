"""Forty million butterflies asleep on one wood at the top of a mountain, and the branches bending down with the weight.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodyshowedthem"
SEED = 4247
NAME = "The Branches Are Bending"
DESCRIPTION = "Forty million butterflies asleep on one wood at the top of a mountain, and the branches bending down with the weight. One of them weighs less than a paper clip. They came from two thousand miles away and not one of them has been here before, and neither has its mother, nor its grandmother. They come to the same trees. All day it looks like dead leaves, and then the sun gets round to it, and the whole wood takes off. It makes a noise like very light rain."
ORIGIN = {
    "maker": "an egg on a leaf, four grandmothers ago",
    "today": "fir trees, and two thousand miles",
    "needs": "the sun to get round to it",
}
G0 = 456.0
H = W.frame([0.30, 0.90, 0.32], [0.90, -0.30, 0.31])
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


WARM = W.unit(UP * 0.62 + F * 0.70 + S * 0.36)


def rise(d):
    return R + 8 + 16 * math.sin(5 * d @ F + 3 * d @ S) * math.cos(4 * d @ UP)


def flutter(w, c, d, f, k, open_, n):
    s = np.cross(d, f)
    w.part = "butterfly"
    for m in (-1, 1):
        v = W.unit(s * m + d * open_)
        u = np.cross(v, f)
        w.plate(c + (v * 17 + f * 6) * k, u, W.unit(v + f * 0.35), (22 * k, 6, 30 * k), C)
        w.plate(c + (v * 14 - f * 15) * k, u, W.unit(v - f * 0.5), (17 * k, 6, 21 * k), C if n % 3 else B)


def one(w):
    # it weighs less than a paper clip
    c = UP * (LEV + 330)
    f = W.unit(F + UP * 0.10)
    s = S
    d = np.cross(f, s)
    d = d if d @ UP > 0 else -d
    w.part = "body"
    for j in range(5):
        w.plate(c + f * (62 - 32 * j) + d * 5, d, f, ((19, 24, 19, 16, 11)[j], (19, 22, 17, 15, 11)[j], 30), B)
    for m in (-1, 1):
        stick(w, c + f * 78 + s * m * 6 + d * 8, c + f * 130 + s * m * 36 + d * 30, 6, 6, B)
        w.plate(c + f * 133 + s * m * 38 + d * 32, d, f, (12, 10, 12), C)
        tilt = 0.42
        v = W.unit(s * m + d * tilt)
        u = W.unit(np.cross(v, f))
        u = u if u @ d > 0 else -u
        w.part = "wing"
        for ring in range(5):                                     # the front one
            r = 40 + 44 * ring
            for j in range(4):
                a = 0.10 + 0.235 * j
                o = v * math.cos(a) + f * math.sin(a)
                w.plate(c + o * r + f * 16, u, o, (r * 0.235 * 0.80 + 6, 9, 41), B if ring == 4 else C)
        for ring in range(4):                                     # and the back one
            r = 38 + 40 * ring
            for j in range(4):
                a = -0.22 - 0.27 * j
                o = v * math.cos(a) + f * math.sin(a)
                w.plate(c + o * r - f * 16, u, o, (r * 0.27 * 0.80 + 5, 9, 37), B if ring == 3 else C)
        w.part = "spot"
        for ring, a0, da, n, r in ((0, 0.08, 0.158, 6, 243), (1, -0.18, 0.19, 5, 183)):
            for j in range(n):
                a = a0 + da * j * (1 if ring == 0 else -1)
                o = v * math.cos(a) + f * math.sin(a)
                w.plate(c + o * r + f * (16 if ring == 0 else -16), u, o, (15, 9, 13), W.BLUE)


def wood(w):
    n = 0
    for i in range(46):
        z = 0.93 - 1.88 * (i + 0.5) / 46
        a = 2.399963 * i + 0.6
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        f = turned(d, UP if abs(z) < 0.9 else F)
        s = np.cross(d, f)
        c = d * (rise(d) + 1)
        tall = 170 + 46 * math.sin(2.1 * i)
        warm = d @ WARM
        w.part = "trunk"
        for h in range(4):
            w.plate(c + d * tall * (h + 0.5) / 4, f, d, (19 - 3 * h, 19 - 3 * h, tall / 4 * 0.95), B)
        for h in range(5):                                        # you can hear them creak
            r = 62 - 9.5 * h
            y = tall * (0.26 + 0.165 * h)
            for j in range(6 if h < 3 else 5):
                g = math.tau * (j + 0.5 * h) / (6 if h < 3 else 5) + i
                o = f * math.cos(g) + s * math.sin(g)
                v = W.unit(o - d * 0.62)
                asleep = warm < 0.45 and (j + h) % 5 != 0 or warm < 0.75 and (j + h) % 2 == 0
                w.part = "bough"
                w.plate(c + d * y + v * r * 0.56, np.cross(v, np.cross(d, o)), v, (24 - 2.4 * h, 7, r * 0.86), A)
                if asleep:
                    n += 1
                    w.part = "asleep"
                    e = c + d * y + v * r * 0.80
                    for q in range(3):
                        w.plate(e - d * (17 + 17 * q) + np.cross(d, o) * 5 * (-1) ** q, W.unit(np.cross(d, o) + o * 0.4 * (-1) ** (q + j)), W.unit(d + o * 0.2), (23 - 5 * q, 7, 18), C if (q + j + h) % 4 else B)


def awake(w):
    # and the whole wood takes off
    k = 0
    for i in range(330):
        g = (i * 0.618034) % 1.0
        z = 1 - 1.15 * (i + 0.5) / 330
        a = 2.399963 * i
        v = turned(WARM, UP)
        u = np.cross(WARM, v)
        d = WARM * z + (v * math.cos(a) + u * math.sin(a)) * math.sqrt(max(0.0, 1 - z * z))
        h = 60 + 420 * g ** 1.3 * (0.45 + 0.55 * max(0.0, z))
        c = d * (R + h)
        if np.linalg.norm(c - UP * (LEV + 330)) < 270:
            continue
        k += 1
        flutter(w, c, d, turned(d, v * math.cos(2.7 * i) + u * math.sin(2.7 * i)), 1.15 - 0.3 * g, (0.2, 0.9, -0.4, 1.6)[i % 4], k)
    for i in range(12):                                           # sh
        d = W.unit(UP * math.cos(0.5 + 0.16 * i) - S * math.sin(0.5 + 0.16 * i) + F * 0.12 * math.sin(1.5 * i))
        person(w, d * (rise(d) + 4), d, turned(d, WARM), (A, W.BLUE, B)[i % 3], (B, A, W.BLUE)[i % 3], (2.4, 0.4) if i % 3 == 0 else (0.4, 0.4), 0.72)


def moss(w):
    def paint(d, i, h):
        if d @ WARM > 0.45:
            return ("sunny", W.BLUE, (i + 2 * h) % 2 == 0, 0)
        return ("moss", A if (i + 2 * h) % 5 == 0 else B if (i + 2 * h) % 5 == 2 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    one(w)
    awake(w)
    wood(w)
    moss(w)
    core(w)
    air.fill(w, "moth", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, 26, 6, second="tree")
    land.first(w, "man", "spot", "body", "wing", "butterfly", "trunk", "asleep", "bough", "sunny", "moss", "core")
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
    "whole": look(WARM * 1050 + UP * 200 - S * 200, UP * 380, 104, UP),
    "one": look(UP * (LEV + 480) - F * 330 + S * 180, UP * (LEV + 330), 104, UP),
    "wood": look(spot(3.6, 1.35) * (R + 96), spot(4.1, 1.05) * (R + 110), 104, spot(3.8, 1.2)),
    "takeoff": look(W.unit(WARM - S * 0.5) * (R + 90), W.unit(WARM + S * 0.4) * (R + 260), 104, WARM),
    "asleep": look(-WARM * 1040, -WARM * 300, 104, UP),
    "far": look(S * 900 - F * 420 + UP * 420, UP * 240, 104, UP),
}
PARTS = {"nucleus": "Flutter", "membrane": "Elevenofthem", "cytoplasm": ("Onthestoop", "clumps"), "sky": "Nothingtoday"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Watusi", "Mass", 2), ("Protoceratops", "Charge", 2), ("Oryx", "Space", 2), ("Styracosaurus", "Charge", 2))]
HIVES = []
