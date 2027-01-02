"""At ten to five in the morning everybody in the country stopped, and drove across to the other side of the road, and stopped again.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theotherright"
SEED = 4239
NAME = "No, the Other Right"
DESCRIPTION = "At ten to five in the morning everybody in the country stopped, and drove across to the other side of the road, and stopped again. They had been told about it for four years. There was a song. All of the signs had been put up in the night with bags over them, and all of the buses had to have their doors cut in the other side. At five o'clock somebody blew a whistle and they went. It was very quiet and very slow and everybody waved."
ORIGIN = {
    "maker": "a government, and one very long night with a pot of paint",
    "today": "eleven thousand signs with bags on",
    "needs": "somebody to blow a whistle at five",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.30, 0.10, 0.95])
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


ROADS = ((0.0, 52.0, 0.0), (0.60, 38.0, 1.3), (-0.60, 38.0, -1.1), (1.05, 32.0, 2.6), (-1.05, 32.0, 0.6))


def rise(d):
    return R - 1


def side(t, at):
    # -1 is the old side and 1 is the new one, and it changes over at one place, and back again at the other end of the world
    x = (t - at + math.pi / 2) % math.tau - math.pi / 2
    if x < math.pi / 2:
        return math.tanh(x * 6.5)
    return -math.tanh((x - math.pi) * 6.5)


def frame(t, q, z, dr, h=0.0):
    d = W.unit(L(t, q + z / R))
    e = W.unit(L(t + 0.004 * dr, q + z / R))
    return d * (R + h), d, W.unit(e - d)


def car(w, p, d, f, k, hue, kind):
    s = np.cross(d, f)
    if kind == 1:                                                 # with the doors on the wrong side
        w.part = "bus"
        for m in (-1, 1):
            for x in range(3):
                w.plate(p + (f * (x - 1) * 38 + s * m * 21 + d * 24) * k, s, f, (24 * k, 7 * k, 36 * k), hue)
                w.plate(p + (f * (x - 1) * 38 + s * m * 21 + d * 51) * k, s, f, (24 * k, 6 * k, 30 * k), W.BLUE)
        for x in (-1, 1):
            w.plate(p + (f * x * 59 + d * 37) * k, f, d, (40 * k, 7 * k, 52 * k), hue)
            w.plate(p + (f * x * 29 + d * 68) * k, d, f, (48 * k, 8 * k, 57 * k), hue)
        n = 46
    else:
        w.part = "car"
        w.plate(p + d * 19 * k, d, f, (36 * k, 17 * k, 76 * k), hue)
        w.plate(p + (d * 36 - f * 5) * k, d, f, (31 * k, 16 * k, 38 * k), W.BLUE)
        w.plate(p + (d * 47 - f * 5) * k, d, f, (33 * k, 6 * k, 34 * k), hue)
        n = 25
    w.part = "wheel"
    for x in (-1, 1):
        for m in (-1, 1):
            w.plate(p + (f * x * n + s * m * 25 + d * 8) * k, s, f, (17 * k, 8 * k, 16 * k), B)


def five(w):
    # and they went
    n = 0
    for r, (q, z, at) in enumerate(ROADS):
        ring = math.tau * R * math.cos(q)
        many = int(ring / (165 if r == 0 else 150))
        k = (1.15, 0.8, 0.8, 0.66, 0.66)[r]
        for dr in (-1, 1):
            for i in range(many):
                t = math.tau * (i + 0.25 * dr) / many
                x = (t - at + math.pi) % math.tau - math.pi
                n += 1
                if r == 0 and abs(x) < 0.10:
                    continue
                y = side(t, at)
                if abs(y) < 0.55 and (dr > 0) == (abs(x) < 1.5):   # after you
                    continue
                p, d, f = frame(t, q, z * dr * y, dr, 4)
                e, _, _ = frame(t + 0.02 * dr, q, z * dr * side(t + 0.02 * dr, at), dr, 4)
                f = turned(d, e - p)
                car(w, p, d, f, k, C if dr > 0 else A, 1 if n % 6 == 2 else 0)


def whistle(w):
    d = UP
    p = d * (R + 3)
    w.part = "box"
    for h in range(2):
        hoop(w, p + d * (13 + 23 * h), d, F, 33 - 7 * h, 8, 21, 8, (W.BLUE, C))
    w.plate(p + d * 48, d, F, (50, 7, 50), W.BLUE)
    person(w, p + d * 52, d, F, B, W.BLUE, (2.7, 1.4), 1.75)
    w.part = "flag"
    for m in (-1, 1):
        for j in range(3):
            w.plate(p + d * (228 + 8 * j) + S * m * (62 + 24 * j) * 0.8 + F * 12 * math.sin(j), F, S, (40, 6, 23), C if m > 0 else A)
    for x in (-1, 1):                                             # they took the bags off
        t = 0.42 * x
        d, f = W.unit(L(t, 0)), along(t)
        w.part = "gantry"
        for m in (-1, 1):
            for h in range(4):
                w.plate(d * (R + 26 + 48 * h) + S * m * 128, S, d, (15, 15, 46), B)
        for j in range(6):
            w.plate(d * (R + 205) + S * (j - 2.5) * 46, d, S, (15, 15, 44), B)
        w.part = "sign"
        for g, hue in ((-1, A), (1, C)):                          # this one goes over there
            u = d * (R + 262)
            for j in range(5):
                y = (j - 2) / 2.0
                w.plate(u + S * g * 62 * math.tanh(1.7 * y) + d * 42 * y - f * 9 * g, f, W.unit(d + S * g * 1.4 / math.cosh(1.7 * y) ** 2), (34, 12, 40), hue)
            tip = u + S * g * 60 + d * 70 - f * 9 * g
            for m in (-1, 1):
                w.plate(tip + S * m * 13 - d * 2, f, W.unit(d - S * m * 0.9), (26, 13, 52), hue)


def waving(w):
    i = 0
    for r, (q, z, at) in enumerate(ROADS):
        for m in (-1, 1):
            many = (30, 18, 18, 9, 9)[r]
            for j in range(many):
                i += 1
                t = math.tau * (j + 0.5 * (m > 0)) / many
                p, d, f = frame(t, q, m * (z + (46 if r == 0 else 40)), 1, 3)
                if r < 3 and j % 3 == 1:                          # still got a bag on it
                    w.part = "post"
                    w.plate(p + d * 42, f, d, (9, 9, 78), B)
                    w.part = "sign"
                    hoop(w, p + d * 100, f, d, 15, 6, 8, 8, (C if m > 0 else A,))
                    continue
                person(w, p, d, turned(d, -S * m), W.BLUE if i % 2 else B, (C, A, B)[i % 3], (2.6, 0.5) if i % 3 else (2.4, 2.4), 0.66 if r else 0.76)
    for q, many in ((0.315, 21), (-0.315, 21), (0.83, 15), (-0.83, 15), (1.33, 5), (-1.33, 5)):
        for j in range(many):                                     # with their dressing gowns on
            t = math.tau * (j + 0.3) / many
            p, d, f = frame(t, q, 0, 1, 2)
            s = np.cross(d, f)
            tall = (62, 84, 50)[j % 3]
            w.part = "house"
            for m in (-1, 1):
                w.plate(p + s * m * 31 + d * tall * 0.5, s, d, (64, 8, tall), W.BLUE)
                w.plate(p + f * m * 33 + d * tall * 0.5, f, d, (54, 8, tall), W.BLUE)
                w.part = "roof"
                w.plate(p + s * m * 18 + d * (tall + 15), W.unit(d + s * m * 0.85), f, (46, 8, 76), B)
                w.part = "house"


def tarmac(w):
    def paint(d, i, h):
        q = math.asin(max(-1.0, min(1.0, d @ S)))
        t = math.atan2(d @ F, d @ UP)
        for r, (c, z, at) in enumerate(ROADS):
            x = (q - c) * R
            if abs(x) < z + 24:
                y = side(t, at)
                if r == 0:
                    return ("road", C if abs(x - z * y) < 25 else A if abs(x + z * y) < 25 else W.BLUE, False, 0)
                return ("road", W.BLUE, False, 0)
        return ("grass", W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    whistle(w)
    five(w)
    waving(w)
    tarmac(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boot")
    land.first(w, "man", "flag", "box", "sign", "gantry", "bus", "car", "wheel", "post", "roof", "house", "road", "grass", "core")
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
    "whole": look(S * 560 + UP * 860 - F * 380, UP * 520, 104, UP),
    "over": look(L(-0.62, 0.0, 330), L(0.12, 0.0, 30), 104, UP),
    "road": look(L(-0.98, 0.0, 74), L(-0.45, 0.0, 110), 104, W.unit(L(-0.7, 0))),
    "above": look(UP * 1040 - F * 40, UP * 480, 104, F),
    "lane": look(L(0.62, 0.60, 120), L(1.25, 0.60, 20), 104, W.unit(L(0.9, 0.6))),
    "far": look(-S * 860 + F * 480 + UP * 400, UP * 200, 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Signals", "cytoplasm": ("Commuters", "layers"), "sky": "Holdeverything"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Space", 2), ("Tarsier", "Time", 4), ("MantisShrimp", "Mass", 4), ("Apteryx", "Charge", 4), ("Phyllosoma", "Mass", 4))]
HIVES = []
