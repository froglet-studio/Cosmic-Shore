"""There were sticks. The sticks were right there.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "wholearm"
SEED = 3037
NAME = "Somebody Has Put Their Whole Arm In"
DESCRIPTION = "It is a chocolate fountain. It goes up inside through the middle, and comes out at the top, and falls down over one dish and then a bigger one and then a bigger one, in long smooth curtains with a gap behind them that nobody can see into. There is one of these at the top of the core and one at the bottom. All round there are people with a strawberry on a stick, being good. Somebody has lost a marshmallow, and is going after it with the stick, and somebody else is going after the stick. One small person did not bother with any of that. Fly in behind a curtain, and go all the way round where it is dark, and come out through a gap."
ORIGIN = {
    "maker": "a pump, and somebody's cousin who does weddings",
    "today": "what runs down here runs over the ground, and never lets go of it",
    "needs": "something thick enough to fall in a sheet, and dishes, each bigger than the last",
}
G0 = 456.0
H = W.frame([0.28, 0.44, 0.85], [-0.30, 0.87, -0.39])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

#        how high, and how wide the dish is
DISH = [(985, 78), (850, 178), (690, 300), (500, 452)]


def turn(a):
    return X * math.cos(a) + Z * math.sin(a), Z * math.cos(a) - X * math.sin(a)


def gap(k, a, z):
    """Where a curtain has parted."""
    return math.cos(a * (2 + k) + 1.3 * k + (1 if z > 0 else 2.2)) > 0.86


def fountain(w, z):
    pole = Y * z
    top = 1020
    w.part = "spout"
    for i in range(4):
        r = 16 + 13 * i
        for j in range(8):
            o, v = turn(math.tau * (j + 0.5 * (i % 2)) / 8)
            w.plate(pole * (top + 32 - 4 * i * i) + o * r, W.unit(pole + o * 0.4 * i), v, (15, 8, math.tau * r / 8 * 0.9), C if i % 2 else A)
    for k, (h, wide) in enumerate(DISH):
        n = max(14, round(math.tau * wide / 46))
        w.part = "dish"
        rows = max(2, round(wide * 0.6 / 34))
        for i in range(rows):                                     # the dish, from its lip in
            r = wide * (1 - 0.62 * (i + 0.5) / rows)
            m = max(8, round(math.tau * r / 46))
            for j in range(m):
                o, v = turn(math.tau * (j + 0.5 * (i % 2)) / m)
                w.plate(pole * (h - 26 * (i + 0.3) / rows) + o * r, W.unit(pole - o * 0.10), v, (wide * 0.62 / rows * 0.92, 9, math.tau * r / m * 0.92), A if i else W.BLUE)
        for j in range(n):
            o, v = turn(math.tau * j / n)
            w.plate(pole * (h - 34) + o * (wide - 24), W.unit(o - pole * 1.1), v, (52, 8, math.tau * wide / n * 0.90), B)
        if k == len(DISH) - 1:
            continue
        # the curtain that falls from this one into the next
        w.part = "curtain"
        low, wider = DISH[k + 1]
        fall = h - low - 8
        reach = min(wider * 0.80 - wide, 74)
        rows = max(4, round(fall / 32))
        m = max(20, round(math.tau * wide / 26))
        for j in range(m):
            a = math.tau * (j + 0.5) / m
            if gap(k, a, z):
                continue
            o, v = turn(a)
            ripple = 9 * math.sin(7 * a + 2 * k) + 5 * math.sin(16 * a)
            last = None
            for i in range(rows + 1):
                t = i / rows
                r = wide + 5 + reach * math.sqrt(t) + ripple * t
                p = pole * (h + 12 - fall * t) + o * r
                if last is not None:
                    d = p - last
                    w.plate((p + last) / 2, np.cross(v, d), d, (math.tau * r / m * 0.93, 9, np.linalg.norm(d) * 0.95), W.BLUE if (j // 2) % 9 == 4 else C if (j // 5 + k) % 4 else B)
                last = p
        for i in range(2):                                         # rings where it lands
            r = wide + reach + 26 + 24 * i
            if r > wider - 12:
                continue
            m2 = round(math.tau * r / 40)
            for j in range(m2):
                o, v = turn(math.tau * (j + 0.5 * i) / m2)
                w.plate(pole * (low + 14) + o * r, W.unit(pole + o * 0.35 * (-1) ** i), v, (17, 8, math.tau * r / m2 * 0.88), C)
    w.part = "stem"
    for i in range(12):
        h = 500 + 40 * i
        for j in range(8):
            o, v = turn(math.tau * j / 8 + 0.2 * i)
            w.plate(pole * h + o * 38, o, pole, (28, 8, 37), W.BLUE if i % 2 else A)


def berry(w, c, u, kind):
    s, f = W.tangent_pair(u)
    if kind == 0:
        for i in range(3):
            for j in range(6):
                a = math.tau * (j + 0.5 * i) / 6
                o = s * math.cos(a) + f * math.sin(a)
                x = (17, 14, 7)[i]
                w.plate(c + o * x + u * (6 + 14 * i), W.unit(o + u * (0.1, 0.4, 0.8)[i]), u, (x * 1.05, 6, 15), B)
        for j in range(5):
            a = math.tau * j / 5
            o = s * math.cos(a) + f * math.sin(a)
            w.plate(c + o * 13 - u * 4, W.unit(-u + o * 0.3), o, (9, 5, 20), A)
    else:
        for i in range(2):
            for j in range(7):
                a = math.tau * j / 7
                o = s * math.cos(a) + f * math.sin(a)
                w.plate(c + o * 16 + u * (18 * i), o, u, (13, 6, 17), W.BLUE if i or kind == 1 else C)
        w.plate(c + u * 28, u, s, (25, 6, 25), W.BLUE)


def guests(w):
    n = 22
    for k in range(n):
        a = math.tau * k / n + 0.1
        o, v = turn(a)
        lat = 0.24 * (1 if k % 2 else -1)
        d = W.unit(o * math.cos(lat) + Y * math.sin(lat))
        up = W.unit(o)
        face = W.unit(Y * (1 if k % 2 else -1) - up * 0.0)
        c = o * (G0 + 4) + Y * math.sin(lat) * G0 * 0.6
        if k in (3, 10):
            continue
        w.part = "people"
        size = 0.72 if k % 5 == 4 else 1.0
        person(w, c, up, face, (A, B, W.BLUE)[k % 3], (B, C, A)[k % 3], (1.3, 0.3), size)
        w.part = "stick"
        s = np.cross(up, face)
        q = c + up * 78 * size + s * 19 * size + face * 40
        g = W.unit(face * 0.6 + up * 0.8)
        w.plate(q + g * 40, s, g, (6, 6, 92), W.BLUE)
        berry(w, q + g * 92, g, k % 3)
    # the one who did not bother
    o, v = turn(1.25)
    c = Y * 512 + o * 408
    w.part = "people"
    person(w, c, Y, -o, A, B, (1.6, 0.2), 0.82)
    w.part = "arm"
    s = np.cross(Y, -o)
    for i in range(3):
        w.plate(c + Y * 55 - s * 17 - o * (22 + 27 * i), Y, o, (13, 13, 26), A if i == 0 else C)
    # and one after the stick that is after the marshmallow
    o, v = turn(4.1)
    c = Y * 690 + o * 262
    berry(w, c + Y * 30, W.unit(Y + o), 1)
    w.part = "stick"
    w.plate(c + o * 58 + Y * 58, v, W.unit(o + Y * 0.55), (6, 6, 80), W.BLUE)
    w.part = "people"
    c = Y * 512 + o * 415
    person(w, c, W.unit(Y - o * 0.25), -o, B, C, (2.6, 2.2), 1.15)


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


def core(w):
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    guests(w)
    for z in (-1, 1):
        fountain(w, z)
    core(w)
    land.first(w, "people", "arm", "stick", "spout", "curtain", "dish", "stem", "core")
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


def by(a, r, h):
    return turn(a)[0] * r + Y * h


SHOTS = {
    "whole": look(by(0.7, 1090, 180), Y * 60, 92, Y),
    "fall": look(by(2.2, 540, 1010), Y * 760, 88, Y),
    "arm": look(by(1.62, 610, 640), by(1.25, 330, 540), 84, Y),
    "behind": look(by(3.0, 226, 762), by(3.75, 216, 740), 104, Y),
    "guests": look(by(5.2, 860, 90), by(5.55, 520, 60), 92, turn(5.2)[0]),
    "above": look(Y * 1120 + X * 170, Y * 700, 100, -X),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Spillikins", "cytoplasm": ("Drop", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Calla", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Charge", 4), ("Silkmoth", "Time", 3), ("Beetle", "Mass", 4), ("Swallow", "Space", 4))]
HIVES = []
