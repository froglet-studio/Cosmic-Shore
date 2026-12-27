"""It said two people, five minutes.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thatpolegoes"
SEED = 2689
NAME = "That Pole Goes Somewhere"
DESCRIPTION = "They got to the camp site after dark. One tent has gone up perfectly and there is a light on inside it. One has gone up inside out. One has fallen in on whoever was in it and is walking about. Another has all its poles sprung out, like a very large spider, and one has blown off altogether and is flying round the sky on its ropes with somebody holding on. In every heap of poles there is one left over. Fly in at the front of the good tent, out of the back, and up after the one that got away."
ORIGIN = {
    "maker": "four families and one torch",
    "today": "the things that live here come with their houses already on",
    "needs": "poles, pegs, a mallet, and the piece of paper that was in the bag",
}
G0 = 456.0
H = W.frame([-0.66, 0.50, 0.56], [0.36, 0.86, -0.34])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
SPOTS = [X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(15)]
KIND = ("good", "poles", "blob", "half", "good", "inside", "poles", "half", "blob", "good", "flat", "poles", "half", "good", "inside")


def way(k):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    a = 2.1 * k + 0.4
    f = s * math.cos(a) + f * math.sin(a)
    return d, f, np.cross(d, f)


def arch(w, c, u, f, s, wide, tall, y0, y1, hue, two, gap=None, bend=0.0, K=9):
    """Cloth over hoops: from y0 to y1 along f."""
    rows = max(1, round(abs(y1 - y0) / 46))
    for j in range(rows):
        y = y0 + (y1 - y0) * (j + 0.5) / rows
        t = 1 - 0.32 * (abs(2 * (y - (y0 + y1) / 2) / (y1 - y0))) ** 2.5
        for i in range(K):
            if gap and gap(i, j):
                continue
            q = math.pi * (i + 0.5) / K
            p = c + f * y + s * wide * t * math.cos(q) * 1.0 + u * tall * t * math.sin(q) ** 0.8
            n = W.unit(s * math.cos(q) * tall + u * math.sin(q) * wide)
            v = np.cross(f, n)
            arc = math.pi * (wide + tall) / 2 * t / K
            w.plate(p, W.unit(n + f * bend * math.sin(3 * i + 2 * j)), f, (arc * 1.0, 7, abs(y1 - y0) / rows * 0.95), two if i in (0, K - 1) or j % 3 == 1 else hue)


def rope(w, a, b, hue=W.BLUE):
    v = b - a
    n = max(1, int(np.linalg.norm(v) / 46))
    o = W.unit(np.cross(v, a))
    for i in range(n):
        w.plate(a + v * (i + 0.5) / n, o, v, (6, 6, np.linalg.norm(v) / n * 0.92), hue)


def pole(w, pts, hue):
    for a, b in zip(pts, pts[1:]):
        v = b - a
        w.plate((a + b) / 2, W.unit(np.cross(v, a + b * 0.3 + np.array([1.0, 2, 3]))), v, (10, 10, np.linalg.norm(v) * 0.93), hue)


def camp(w):
    for k, kind in enumerate(KIND):
        d, f, s = way(k)
        hue, two = (A, B, C)[k % 3], (B, C, A)[k % 3]
        c = d * (G0 - 12)
        w.part = "tent"
        big = 1.35 if k == 0 else 1.0
        if kind == "good":
            arch(w, c, d, f, s, 112 * big, 132 * big, -140 * big, 140 * big, hue, two)
            w.part = "rope"
            for z in (-1, 1):
                for y in (-1, 0, 1):
                    a = c + f * y * 105 * big + s * z * 86 * big + d * 92 * big
                    e = W.unit(c + f * y * 135 * big + s * z * 178 * big) * (G0 + 6)
                    rope(w, a, e)
                    w.plate(e, s, W.unit(d + s * z * 0.4), (9, 9, 24), two)
            w.part = "lamp"
            for o in W.fibonacci(12):
                w.plate(c + d * 82 * big + o * 22, o, W.unit(np.cross(o, f + d * 0.2)), (17, 8, 17), C)
        elif kind == "half":                                     # one end up
            for j in range(5):
                h = 128 * (1 - j / 4.3) ** 0.8 + 14
                for i in range(8):
                    q = math.pi * (i + 0.5) / 8
                    p = c + f * (110 - 52 * j) + s * (104 + 6 * j) * math.cos(q) + d * h * math.sin(q) ** 0.8
                    n = W.unit(s * math.cos(q) * h + d * math.sin(q) * 104 - f * 30)
                    w.plate(p, n, W.unit(f - n * (f @ n)), (math.pi * (104 + h) / 2 / 8, 7, 49), two if j == 1 else hue)
            w.part = "people"
            e = W.unit(d * G0 - f * 190 + s * 40)
            g = W.unit(f - e * (f @ e))
            person(w, e * (G0 - 4), e, g, two, hue, (2.5, 1.0), 1.5)
        elif kind == "poles":                                    # like a spider
            w.part = "pole"
            for i in range(9):
                b = math.tau * i / 9 + k
                o = f * math.cos(b) + s * math.sin(b)
                high, out = 170 + 46 * (i % 3), 128 + 30 * (i % 2)
                pts = [c + d * (30 + high * math.sin(math.pi * 0.92 * t)) + o * (12 + out * t * (1.15 if i % 4 else 0.7)) + np.cross(d, o) * 26 * math.sin(3 * t) for t in np.linspace(0, 1, 7)]
                pole(w, pts, (hue, two)[i % 2])
            w.part = "people"
            e = W.unit(d * G0 + s * 205)
            g = W.unit(d * G0 - e * G0)
            g = W.unit(g - e * (g @ e))
            person(w, e * (G0 - 4), e, g, hue, two, (0.3, 2.0), 1.5)
            x = np.cross(e, g)
            w.plate(e * G0 + (e * 132 + g * 20) * 1.5, x, W.unit(x + e * 0.4), (10, 10, 110), C)
        elif kind == "blob":                                     # somebody is in there
            for i, o in enumerate(W.fibonacci(64)):
                if o @ np.array([0, 0, 1.0]) < -0.55:
                    continue
                q = s * o[0] + f * o[1] + d * o[2]
                r = 78 * (1 + 0.16 * math.sin(5 * o[0] + 4 * o[1] + k))
                w.plate(c + d * 72 + s * o[0] * r * 1.15 + f * o[1] * r + d * o[2] * r * 1.12, W.unit(q + s * 0.2 * math.sin(3 * i)), W.unit(np.cross(q, f + s * 0.3)), (35, 8, 38), two if o[2] < -0.2 else hue)
            for z, x in ((-1, 0.4), (1, 1.1)):                   # hands, trying to find the way out
                p = c + d * 118 + s * z * 98 + f * 20
                w.plate(p, f, W.unit(s * z + d * x), (24, 22, 66), hue)
            w.part = "people"
            for z in (-1, 1):
                w.plate(c + d * 13 + s * z * 24 + f * 4, f, d, (17, 24, 26), W.BLUE)
        elif kind == "inside":                                   # a bowl
            for j in range(4):
                r, h = 34 + 42 * j, 18 + 9 * j * j + 14 * j
                m = 8 + 5 * j
                for i in range(m):
                    b = math.tau * (i + 0.5 * (j % 2)) / m
                    o = f * math.cos(b) + s * math.sin(b)
                    n = W.unit(d - o * (0.25 + 0.42 * j))
                    w.plate(c + d * h + o * r, n, np.cross(n, o), (46, 8, math.tau * r / m * 0.92), two if j == 3 else hue)
            w.part = "people"
            person(w, c + d * 26, d, f, two, hue, (1.2, 1.2), 1.4)
        else:                                                    # flat, and a person on top of it reading
            for i in range(5):
                for j in range(5):
                    e = W.unit(c + f * (i - 2) * 52 + s * (j - 2) * 52)
                    w.plate(e * (G0 + 9 + 5 * math.sin(2 * i + 3 * j)), W.unit(e + f * 0.2 * math.sin(2 * i + j)), f, (49, 8, 49), hue if (i + j) % 2 else two)
            w.part = "people"
            person(w, d * (G0 + 14), d, f, two, W.BLUE, (1.5, 1.5), 1.6)
            w.plate(d * (G0 + 14) + (d * 92 + f * 52) * 1.6, W.unit(f - d * 0.3), s, (66, 5, 92), W.BLUE)


def away(w):
    """The one that got away."""
    a0 = W.unit(Y * 0.8 + X * 0.5)
    s = W.unit(np.cross(a0, Z))
    f = np.cross(s, a0)
    c = a0 * 850
    u = W.unit(a0 * 0.75 + f * 0.65)
    g = np.cross(u, s)
    g = W.unit(g - u * (g @ u))
    w.part = "kite"
    arch(w, c, u, g, np.cross(u, g), 150, 125, -190, 190, C, A, None, 0.14, 10)
    w.part = "rope"
    hand = a0 * 640 - f * 60
    for z in (-1, 1):
        for y in (-1, 1):
            rope(w, c + g * y * 150 + np.cross(u, g) * z * 118 + u * 10, hand + s * z * 8, B)
    v = W.unit(a0 * 0.75 + f * 0.6)
    person(w, hand - v * 126 * 1.7, v, W.unit(np.cross(s, v)), B, A, (2.95, 2.95), 1.7)
    w.part = "kite"
    for z in (-1, 0, 1):                                         # and pegs, coming along too
        for i in range(4):
            w.plate(c - f * (230 + 40 * i) + s * z * (60 + 20 * i) - a0 * (30 + 26 * i), s, W.unit(f + a0 * 0.3 * z), (10, 10, 30), B)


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
    """A field, mown in stripes, with somebody's torch going round it."""
    ball(w, 34, 12, lambda lat, q: ((B, 0) if int((lat + math.pi / 2) / math.pi * 34) % 9 == 4 else (W.BLUE, 0)))


def build(w):
    camp(w)
    away(w)
    core(w)
    land.first(w, "people", "lamp", "tent", "kite", "pole", "rope", "core")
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


def by(k, a, b, h, th=90, fov=92):
    d, f, s = way(k)
    return look(d * (G0 + h) + f * a + s * b, d * (G0 + th), fov, d)


KITE = W.unit(Y * 0.8 + X * 0.5)
SHOTS = {
    "whole": look(W.unit(KITE + Z * 0.9) * 1090, KITE * 180, 94, KITE),
    "good": by(0, 430, 150, 150),
    "inside": by(0, 130, 0, 80, 60, 100),
    "poles": by(1, 330, 230, 190, 120),
    "blob": by(2, 330, 60, 150),
    "kite": look(KITE * 760 + np.cross(KITE, Z) * 430, KITE * 780, 94, KITE),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Hourglasses", "cytoplasm": ("Tenpastten", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Space", 4), ("Hare", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
