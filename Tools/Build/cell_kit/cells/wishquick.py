"""One a minute, if you are patient. Tonight nobody has had to be.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "wishquick"
SEED = 2833
NAME = "Quick, Wish for Something"
DESCRIPTION = "Once a year we go through the place where a comet used to be, and all the grit it left comes down at the same time. Every one of them is coming from the same spot in the sky, so they open out as they pass, like the ribs of an umbrella. There are thirty big ones, each with a hot front and a long tail. Down on the hill there is a blanket, and four people lying on it with their feet together, and a flask. One of them has seen every single one. One of them has been looking the wrong way the whole time. Fly up a tail to the spot where they all begin."
ORIGIN = {
    "maker": "the crumbs of a comet, and the air they run into",
    "today": "nothing here falls unless it is pushed",
    "needs": "a dark night, a hill, and a blanket",
}
G0 = 456.0
H = W.frame([0.30, 0.18, 0.94], [-0.10, 0.98, -0.16])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
FROM = Y * 1080.0
HILL = W.unit(Y * 0.86 + X * 0.5)


def tracks():
    """From the one spot, opening out, passing the core and going on down the sides."""
    out = []
    for k in range(30):
        a = 2.39996 * k + 0.3
        q = X * math.cos(a) + Z * math.sin(a)
        wide = (0.72, 1.02, 1.34)[k % 3]
        far = 0.42 + 0.56 * ((k * 0.618) % 1)
        out.append((q, wide, far, k))
    return out


def at(q, wide, t):
    """How far along, 0 at the spot and 1 right round at the bottom."""
    e = math.pi * t
    r = 1080 - 330 * math.sin(e) ** 0.9 * (1.55 - 0.78 * wide) + 60 * wide * math.sin(e)
    r = min(r, 1085)
    return (Y * math.cos(e) + q * math.sin(e)) * r


def meteors(w):
    for q, wide, far, k in tracks():
        hue = (C, A, B)[k % 3]
        n = 26
        long = 0.40 + 0.16 * (k % 3)
        s = np.cross(Y, q)
        w.part = "head"
        p, v = at(q, wide, far), W.unit(at(q, wide, far + 0.01) - at(q, wide, far))
        big = 23 + 5 * (k % 4)
        for i in range(3):
            r = big * (0.55, 1.0, 0.8)[i]
            for j in range(6):
                a = math.tau * (j + 0.5 * i) / 6
                e = s * math.cos(a) + np.cross(v, s) * math.sin(a)
                w.plate(p + e * r + v * (26, 4, -24)[i], W.unit(e + v * (1.0, 0.1, -0.5)[i]), W.unit(v - e * (1.0, 0.1, -0.5)[i]), (r * 1.02, 11, 27), C)
        w.plate(p + v * 40, v, s, (big * 0.8, 9, big * 0.8), W.BLUE)
        w.part = "tail"
        for i in range(n):
            t = i / n
            f0, f1 = far - 0.03 - long * far * t, far - 0.03 - long * far * (t + 0.88 / n)
            if f1 < 0.055:
                break
            p0, p1 = at(q, wide, f0), at(q, wide, f1)
            v = W.unit(p0 - p1)
            for j in range(4):
                if i > 12 and (j + i) % 2:
                    continue
                a = math.tau * j / 4 + 0.35 * i
                e = s * math.cos(a) + np.cross(v, s) * math.sin(a)
                r = big * (1.15 - 0.95 * t)
                w.plate((p0 + p1) / 2 + e * r, e, v, (big * 1.05 * (1 - 0.75 * t), 7, np.linalg.norm(p0 - p1)), C if i < 3 else hue)


def spot(w):
    """Where they come from. Nothing is there at all, so there is a ring round it."""
    w.part = "spot"
    for i, r in enumerate((96, 150)):
        n = 18 + 8 * i
        for j in range(n):
            a = math.tau * j / n
            e = X * math.cos(a) + Z * math.sin(a)
            w.plate(Y * (1064 - 14 * i) + e * r, Y, e, (9, 7, 34), A if (i + j) % 2 else W.BLUE)


def hill(w):
    w.part = "blanket"
    d = HILL
    s, f = W.tangent_pair(d)
    for i in range(6):
        for j in range(6):
            w.plate(d * (G0 + 9) + s * (i - 2.5) * 45 + f * (j - 2.5) * 45, d, s, (42, 7, 42), C if (i + j) % 2 else A)
    w.part = "people"
    for j in range(4):                                             # feet together, heads out
        a = math.tau * (j + 0.5) / 4
        q = s * math.cos(a) + f * math.sin(a)
        c = d * (G0 + 26) + q * 16
        up = d if j != 2 else -d
        person(w, c, q, up, (B, W.BLUE, C, B)[j], (A, C, B, W.BLUE)[j], ((0.3, 0.3), (0.3, 2.7), (0.4, 0.4), (2.4, 0.3))[j], 1.25)
    w.part = "flask"
    c = d * (G0 + 14) + s * 152 + f * 40
    for i in range(3):
        for j in range(6):
            a = math.tau * (j + 0.5 * (i % 2)) / 6
            e = s * math.cos(a) + f * math.sin(a)
            w.plate(c + d * (14 + 27 * i) + e * (19, 19, 13)[i], e, d, ((20, 20, 13)[i], 7, 25), (B, W.BLUE, C)[i])
    w.part = "grass"
    for k, o in enumerate(W.fibonacci(330)):
        e = X * o[0] + Y * o[1] + Z * o[2]
        if e @ d > 0.915:
            continue
        g, h = W.tangent_pair(e)
        for z in (-1, 1):
            t = W.unit(e + (g * math.sin(k) + h * math.cos(k)) * 0.35 * z)
            w.plate(e * (G0 + 1) + t * 22 + g * z * 8, np.cross(t, g + h * 0.3), t, (8, 5, 42), B if k % 3 else W.BLUE)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    hill(w)
    spot(w)
    meteors(w)
    core(w)
    land.first(w, "people", "flask", "blanket", "head", "spot", "tail", "grass", "core")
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
    "whole": look(-Y * 1130 + Z * 160, X * 0, 100, Z),
    "blanket": look(HILL * 760 + W.unit(Z - HILL * (Z @ HILL)) * 210, HILL * 470, 80, W.unit(Y - X * 0.5)),
    "up": look(HILL * 530, FROM, 104, X),
    "spot": look(Y * 560 + X * 330 + Z * 160, FROM, 104, Z),
    "tail": look(at(X * math.cos(0.3) + Z * math.sin(0.3), 0.72, 0.30) * 0.86, at(X * math.cos(0.3) + Z * math.sin(0.3), 0.72, 0.02), 98, X),
    "below": look(-Y * 900 + X * 200, Z * 500 + Y * 100, 100, -Y),
}
PARTS = {"nucleus": "Suds", "membrane": "Roots", "cytoplasm": ("Dust", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Foxglove", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Hare", "Time", 3), ("Silkmoth", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
