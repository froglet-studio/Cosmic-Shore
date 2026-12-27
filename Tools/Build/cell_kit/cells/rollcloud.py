"""It comes in the morning, and it does not make a sound.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "rollcloud"
SEED = 2741
NAME = "Here Comes the Next One"
DESCRIPTION = "Very early, on a few mornings of the year, a cloud comes in from the sea that is as long as a country and quite round, and it rolls. Then behind it there is another. Five of them are going over the core here, one after the other, each a great long tube wound out of ropes of mist that go up the front and over the top and down the back. They are hollow. The first is ragged and nearly done, and the last is the smoothest and has only just been made. The shadows go across the ground underneath. Fly along the front of one, where the air goes up, or go in at a gap and right round the inside."
ORIGIN = {
    "maker": "two winds from the sea that meet in the night",
    "today": "the mist here drifts about in pieces and never makes anything",
    "needs": "a flat coast, a cold dawn, and nobody awake",
}
G0 = 456.0
H = W.frame([-0.28, 0.86, 0.42], [0.80, 0.42, -0.42])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
# where along the way each one is, how thick, how many ropes, how worn
ROLLS = ((0.98, 92, 11, 0.36), (0.50, 114, 13, 0.18), (-0.02, 128, 15, 0.06), (-0.56, 118, 14, 0.02), (-1.02, 92, 11, 0.0))


def middle(k, a):
    """The line down the inside of roll k."""
    lat, thick, _, worn = ROLLS[k]
    e = lat + 0.055 * math.sin(2 * a + 1.3 * k) + worn * 0.10 * math.sin(5 * a)
    r = 768 + 30 * math.sin(3 * a + 2 * k)
    return ((X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)) * r


def rolls(w):
    w.part = "roll"
    for k, (lat, thick, ropes, worn) in enumerate(ROLLS):
        round_ = math.tau * 768 * math.cos(lat)
        n = int(round_ / 46)
        turns = max(3, round(round_ / 900))
        gap0 = 1.1 * k
        for q in range(ropes):
            for i in range(n):
                a0, a1 = math.tau * i / n, math.tau * (i + 0.94) / n
                am = (a0 + a1) / 2
                if abs((am - gap0 + math.pi) % math.tau - math.pi) < 0.16 + worn * 0.35:
                    continue                                     # the way in
                if worn and math.sin(7.3 * i + 3.1 * q) + 0.8 * math.sin(2.1 * i) > 2.0 - 3.6 * worn:
                    continue                                     # coming apart
                def fn(a):
                    p = middle(k, a)
                    v = W.unit(middle(k, a + 0.003) - middle(k, a - 0.003))
                    o = W.unit(p - v * (p @ v))
                    s = np.cross(v, o)
                    b = math.tau * q / ropes + turns * a
                    e = o * math.cos(b) + s * math.sin(b)
                    t = thick * (1 + worn * 0.5 * math.sin(3 * a * k + 4 * q))
                    return p + e * t, e, o
                (p0, e, o), (p1, _, _) = fn(a0), fn(a1)
                low = e @ o
                hue = C if low > 0.45 else A if low < -0.45 else (W.BLUE if q % 2 else B)
                w.plate((p0 + p1) / 2, e, p1 - p0, (math.tau * thick / ropes * 0.78, 8, np.linalg.norm(p1 - p0)), hue)


def shadow(w):
    w.part = "shadow"
    for k, (lat, thick, _, worn) in enumerate(ROLLS):
        n = max(20, round(math.tau * G0 * math.cos(lat) / 48))
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            for z in (-1, 0, 1):
                d = W.unit(W.unit(middle(k, a)) - Y * 0.10 + Y * z * 0.085)
                t = np.cross(Y, d)
                w.plate(d * (G0 + 6), d, t, (36, 8, math.tau * G0 * math.cos(lat) / n * 0.90), B)


def coast(w):
    """The sea is where they come from; a jetty, some boats, and one person awake after all."""
    w.part = "wave"
    for i in range(9):
        lat = -1.32 + 0.035 * i
        n = max(8, round(math.tau * G0 * math.cos(lat) / 40))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            if (j + i) % 3 == 0:
                continue
            d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + Y * math.sin(lat)
            w.plate(d * (G0 + 12), W.unit(d - Y * 0.35), np.cross(Y, d), (9, 8, 31), A)
    w.part = "mill"
    for k in range(5):                                           # wind pumps, all turned to look
        a, lat = 0.6 + 1.27 * k, (-0.30, 0.24, -0.80, 0.74, 0.20)[k]
        d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + Y * math.sin(lat)
        f = W.unit(-Y + d * (Y @ d))
        s = np.cross(d, f)
        for z in (-1, 1):
            for q in (-1, 1):
                for i in range(3):
                    g = 26 - 6 * i
                    w.plate(d * (G0 + 18 + 38 * i) + s * z * g + f * q * g, s, W.unit(d - (s * z + f * q) * 0.15), (7, 7, 36), W.BLUE)
        c = d * (G0 + 128) + f * 14
        for j in range(12):
            b = math.tau * j / 12
            e = s * math.cos(b) + d * math.sin(b)
            w.plate(c + e * 30, W.unit(f + np.cross(f, e) * 0.5), e, (12, 5, 38), C)
        w.plate(c - f * 62, s, f, (6, 6, 70), W.BLUE)
        w.plate(c - f * 104, s, f, (34, 5, 30), C)
    w.part = "people"
    d = W.unit(X * math.cos(3.9) * 0.95 + Z * math.sin(3.9) * 0.95 - Y * 0.27)
    f = W.unit(-Y + d * (Y @ d))
    person(w, d * (G0 - 4), d, f, A, C, (0.3, 0.3), 1.8)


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
    coast(w)
    rolls(w)
    shadow(w)
    core(w)
    land.first(w, "people", "mill", "roll", "shadow", "wave", "core")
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


def along(k, a, side, up, ahead, fov=98):
    p = middle(k, a)
    v = W.unit(middle(k, a + 0.01) - middle(k, a - 0.01))
    o = W.unit(p - v * (p @ v))
    return look(p + o * up + np.cross(v, o) * side, middle(k, a + ahead) + o * up * 0.3, fov, o)


SHOTS = {
    "whole": look(W.unit(X + Y * 0.12 + Z * 0.3) * 1090, X * 0, 98, Y),
    "front": along(2, 3.3, 230, -40, 0.35),
    "inside": along(3, 1.1 * 3 + 0.6, 0, 0, 0.30, 100),
    "under": look(W.unit(X * math.cos(3.9) + Z * math.sin(3.9) - Y * 0.27) * 545 + Y * 120, -Y * 620 + (X * math.cos(3.9) + Z * math.sin(3.9)) * 760, 102, X * math.cos(3.9) + Z * math.sin(3.9)),
    "gap": along(4, 1.1 * 4 - 0.55, 60, 10, 0.55, 96),
    "worn": along(0, 2.0, 270, 90, 0.4),
}
PARTS = {"nucleus": "Storm", "membrane": "Swirl", "cytoplasm": ("Thunderstorm", "streams"), "sky": "Nursery"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lupin", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Crane", "Time", 3), ("Firefly", "Charge", 4), ("Ray", "Mass", 3))]
HIVES = []
