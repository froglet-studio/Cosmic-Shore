"""Wash at forty, dry flat.
"""
import math

import numpy as np

import land
import world as W

KEY = "flatbefore"
SEED = 2459
NAME = "It Will Only Crease Again"
DESCRIPTION = "The core is a striped shirt that has been left in the basket for a week, and it is nothing but creases. An iron as big as a ship is going round it with the steam coming off, and behind the iron the cloth lies perfectly flat and every stripe runs straight. In front of it the stripes are all over the place. It has done about two thirds of the way round, and where it started there is already a new crease. Fly along the flat part until you catch up with the iron, then go on into the folds."
ORIGIN = {
    "maker": "somebody with an interview in the morning",
    "today": "the ground here wrinkles as it likes and stays that way",
    "needs": "cloth, heat, and a little water",
}
G0 = 456.0
H = W.frame([0.36, 0.84, 0.40], [0.86, -0.48, 0.14])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
IRON = 4.05                                                      # how far round it has got
WIDE = 0.62                                                      # the band it is doing, either side of the middle


def rough(b, q):
    """0 where it has been ironed, 1 in the middle of the creases."""
    done = (q % math.tau) < IRON - 0.10
    edge = max(0.0, min(1.0, (abs(b) - WIDE + 0.08) / 0.16))
    if done:
        start = max(0.0, 1 - (q % math.tau) / 0.16)
        return max(edge, start)
    return 1.0


NOISE = [(np.array(d), f, p) for d, f, p in (((0.9, 0.2, 0.4), 5.6, 0.3), ((-0.3, 0.9, 0.3), 6.8, 1.9), ((0.4, -0.5, 0.8), 7.7, 4.0), ((-0.7, -0.4, 0.6), 4.6, 2.2))]


def cloth(b, q):
    """(place, which bit of the shirt this was before it was creased)"""
    d = Y * math.sin(b) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(b)
    r = rough(b, q)
    h = 0.0
    for v, f, p in NOISE:
        h += 1 - abs(math.sin(f * (v @ d) + p + 0.7 * math.sin(3 * (d @ X) + p)))         # sharp along the top, like cloth
    h = 84 * (max(0.0, h - 1.25)) * r
    slip = r * (0.16 * math.sin(7 * q + 3 * b) + 0.11 * math.sin(5 * b * 2 - 6 * q))
    return d * (G0 - 12 + h), b + slip


def shirt(w):
    w.part = "shirt"
    m = 58
    for j in range(m):
        b = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(b)
        n = max(6, round(math.tau * r / 34))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            c, was = cloth(b, q)
            e = 0.012
            s = cloth(b, q + e / max(0.2, math.cos(b)))[0] - cloth(b, q - e / max(0.2, math.cos(b)))[0]
            v = cloth(b + e, q)[0] - cloth(b - e, q)[0]
            u = W.unit(np.cross(s, v))
            u = u if u @ c > 0 else -u
            k = math.floor(was / 0.108 + 0.5)
            hue = A if k % 2 == 0 and abs(was / 0.108 - k) < 0.5 else W.BLUE
            if k % 6 in (3,) and hue is not A:
                hue = C
            up = W.unit(v - u * (v @ u))
            w.plate(c, u, W.unit(s), (min(40, math.pi * G0 / m * 0.96 * max(1, np.linalg.norm(v) / (2 * e * G0))), 7, min(56, math.tau * r / n * 0.96 * max(1, np.linalg.norm(s) / (2 * e * G0)))), hue)
            if (3 * i + 5 * j) % 47 == 0:
                w.sow(c, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "button"                                            # down the front
    for i in range(8):
        q = 0.5 + 0.45 * i
        c = cloth(0.0, q)[0]
        d = W.unit(c)
        s, f = W.tangent_pair(d)
        for k in range(8):
            a = math.tau * k / 8
            g = s * math.cos(a) + f * math.sin(a)
            w.plate(d * (G0 + 8) + g * 17, d, np.cross(d, g), (12, 9, 13), B)


def iron(w):
    q = IRON
    d = X * math.cos(q) + Z * math.sin(q)
    f = Z * math.cos(q) - X * math.sin(q)
    s = Y
    c = d * (G0 + 14)
    L = 330.0                                                    # heel to point
    half = lambda x: 128 * math.sqrt(max(0.0, 1 - max(0.0, (x - 0.18) / 0.82) ** 2.0))
    bend = lambda x: -d * (((x - 0.45) * L) ** 2) / (2 * G0)
    P = lambda x, y, h: c + f * (x - 0.45) * L + s * y + d * h + bend(x) * (1 - min(1, h / 90))
    w.part = "iron"
    n = 12
    for j, (h, k, hue) in enumerate(((5, 1.0, W.BLUE), (26, 1.02, B), (54, 0.92, B), (82, 0.74, B))):
        for i in range(n):
            x0, x1 = i / n, (i + 1) / n
            for z in (-1, 1):
                p0, p1 = P(x0, z * half(x0) * k, h), P(x1, z * half(x1) * k, h)
                w.plate((p0 + p1) / 2, np.cross(p1 - p0, d) * z, p1 - p0, (19 if j == 0 else 27, 10, np.linalg.norm(p1 - p0) * 0.96), hue)
        for i in range(5):
            w.plate(P(0.0, (i - 2) * 50 * k, h), -f, s, (19 if j == 0 else 27, 10, 48 * k), hue)
    for i in range(9):                                           # the top of it
        x = (i + 0.7) / 10.5
        a = half(x) * 0.66
        for k in range(3):
            w.plate(P(x, (k - 1) * a * 0.66, 100 - 5 * abs(k - 1)), W.unit(d + s * (k - 1) * 0.25), f, (a * 0.64, 9, L / 10.5 * 0.96), B)
    w.part = "handle"
    for i in range(13):
        t = i / 12
        e = lambda t: P(0.10 + 0.56 * t, 0, 104 + 92 * math.sin(math.pi * t) ** 0.55)
        a, b = e(max(0.004, t - 0.035)), e(min(0.996, t + 0.035))
        w.plate(e(t), np.cross(b - a, s), b - a, (34, 30, min(46, np.linalg.norm(e(min(1, t + 0.042)) - e(max(0, t - 0.042))) * 0.93)), C)
    w.part = "dial"
    for k in range(10):
        a = math.tau * k / 10
        g = f * math.cos(a) + s * math.sin(a)
        w.plate(P(0.38, 0, 118) + g * 27, W.unit(g + d * 0.4), np.cross(d, g), (17, 8, 15), A)
    w.part = "flex"                                              # out of the back and away
    pts = []
    for i in range(80):
        t = i / 79
        a = q - 0.40 - 2.1 * t
        b = 0.55 * math.sin(3.4 * t) + 0.16 * math.sin(14 * t)
        g = Y * math.sin(b) + (X * math.cos(a) + Z * math.sin(a)) * math.cos(b)
        pts.append(g * (G0 + 130 + 420 * math.sin(math.pi / 2 * t) + 34 * math.sin(11 * t)))
    pts = W.resample(np.array([P(0.08, 0, 150), P(-0.10, 0, 172)] + pts), 34)
    for a, b in zip(pts, pts[1:]):
        g = W.tangent_pair(W.unit(b - a))[0]
        for z in (-1, 1):
            w.plate((a + b) / 2 + g * z * 7, g, b - a, (15, 9, np.linalg.norm(b - a) * 0.95), C if z > 0 else W.BLUE)


def steam(w):
    """Rolling up off both sides."""
    w.part = "steam"
    d = X * math.cos(IRON) + Z * math.sin(IRON)
    f = Z * math.cos(IRON) - X * math.sin(IRON)
    for k in range(9):
        z = 1 if k % 2 else -1
        x = (k // 2) / 4
        base = d * (G0 + 24) + f * (x - 0.6) * 300 + Y * z * (150 + 10 * k)
        big = 62 - 4 * k
        line = lambda t: base + d * (360 - 24 * k) * t + Y * z * (90 * t + 40 * math.sin(3 * t)) - f * 210 * t * t
        n = 11
        for i in range(n):
            t = (i + 0.5) / n
            r = 10 + big * 0.75 * t * (1.25 - t * 0.5)
            c = line(t)
            v = W.unit(line(t + 0.02) - line(t - 0.02))
            s, g = W.tangent_pair(v)
            m = 5
            for j in range(m):
                a = math.tau * j / m + 2.2 * t * math.tau / 2 + k
                e = s * math.cos(a) + g * math.sin(a)
                w.plate(c + e * r, W.unit(e - v * 0.25), W.unit(np.cross(v, e) + v * 0.6), (15 + 9 * t, 6, 14 + 26 * t), A if j % 5 == 0 else W.BLUE)


def basket(w):
    """And there is all this still to do."""
    w.part = "basket"
    rng = np.random.default_rng(SEED)
    for k, (b, q) in enumerate(((1.30, 5.0), (-1.28, 5.9), (-1.12, 2.4))):
        d = Y * math.sin(b) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(b)
        s, f = W.tangent_pair(d)
        c = d * (G0 + 70)
        hue = W.TEAMS[(k + 1) % 3]
        for j in range(5):
            r = 74 + 11 * j
            n = 14
            for i in range(n):
                a = math.tau * (i + 0.5 * (j % 2)) / n
                g = s * math.cos(a) + f * math.sin(a)
                w.plate(c + d * 27 * j + g * r, W.unit(g - d * 0.35), np.cross(d, g), (22, 8, math.tau * r / n * 0.90), hue)
        for i in range(24):                                      # over the top
            a, r = rng.uniform(0, math.tau), 88 * math.sqrt(rng.random())
            g = s * math.cos(a) + f * math.sin(a)
            t = W.unit(g * rng.normal() + np.cross(d, g) * rng.normal() + d * 0.5)
            w.plate(c + g * r + d * (132 + 42 * (1 - r / 88)), W.unit(d + g * rng.normal() * 0.6), t, (30, 7, 58), W.TEAMS[(i + k) % 3] if i % 2 else W.BLUE)


def build(w):
    iron(w)
    basket(w)
    steam(w)
    shirt(w)
    land.first(w, "iron", "handle", "dial", "button", "basket", "flex", "shirt", "steam")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




def on(b, q, h, b2, q2, h2, fov=90, up=None):
    g = lambda b, q: Y * math.sin(b) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(b)
    return look(g(b, q) * (G0 + h), g(b2, q2) * (G0 + h2), fov, g(b, q) if up is None else up)


SHOTS = {
    "whole": on(0.42, IRON - 0.75, 640, 0.0, IRON - 0.35, -220, 92, Y),
    "behind": on(0.10, IRON - 1.15, 150, 0.0, IRON - 0.30, 80, 90),
    "flat": on(-0.12, 0.9, 120, 0.06, 1.9, 20, 94),
    "ahead": on(0.20, IRON + 1.15, 210, 0.0, IRON + 0.2, 60, 90),
    "folds": on(-0.35, 5.0, 130, -0.05, 5.8, 20, 96),
    "steam": on(0.95, IRON - 0.05, 330, 0.30, IRON, 190, 88),
}
PARTS = {"nucleus": "Druse", "membrane": "Washing", "cytoplasm": ("Laundry", "funnel"), "sky": "Attheplugend"}
FLORA = [
    {"species": "Foxglove", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 6), ("Firefly", "Charge", 4), ("Swallow", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
