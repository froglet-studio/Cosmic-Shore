"""A fleet of stone ships that never went anywhere: what is left when wind has carried off the rest.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "grainatatime"
SEED = 3192
NAME = "The Wind Did All of This by Itself"
DESCRIPTION = "There was a plain here as high as the tops. The wind has blown the same way over it since before there was anybody, with a little sand in its hand, and rubbed. What it could not get hold of is still here, and it is all the same shape, blunt in front and long behind, like a fleet of ships turned over, or a great many dogs lying down. A boat builder would tell you that it is the right shape. You can fly between them down the wind and never touch a side. Now turn round, and go back up it, and see what they have been looking at all this time."
ORIGIN = {
    "maker": "one wind, one handful of sand and no hurry at all",
    "today": "soft layers cut back and hard ones left as shelves",
    "needs": "a shape that the air can get round without a fuss",
}
G0 = 456.0
H = W.frame([0.10, 0.62, 0.78], [-0.10, 0.78, -0.62])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

# The wind goes round the core from west to east, a little nearer the pole each time.


def place(q, lat, r):
    return ((X * math.cos(q) + Z * math.sin(q)) * math.cos(lat) + Y * math.sin(lat)) * r


SHIPS = []
for _row, _lat in enumerate((-1.02, -0.60, -0.20, 0.20, 0.60, 1.02)):
    _n = max(3, round(6.4 * math.cos(_lat)))
    for _i in range(_n):
        _k = len(SHIPS)
        _t = (_k * 0.618) % 1
        SHIPS.append((math.tau * (_i + 0.5 * (_row % 2) + 0.10 * math.sin(3 * _k)) / _n, _lat + 0.03 * math.sin(5 * _k),
                      250 + 130 * _t, 74 + 26 * ((_k * 0.382) % 1), 330 + 260 * ((_k * 0.755) % 1)))


def ship(w, k):
    """Courses of rock, every one the outline of a hull, the soft ones cut in."""
    q, lat, long, wide, tall = SHIPS[k]
    long *= min(1.0, 0.55 + 0.6 * math.cos(lat))
    d = place(q, lat, 1)
    v = W.unit(place(q + 0.01, lat, 1) - d)                       # down the wind
    s = np.cross(d, v)
    courses = max(5, round(tall / 58))
    step = tall / courses
    w.part = "rock"
    for g in range(courses):
        t = (g + 0.5) / courses
        soft = g % 3 == 1
        size = (1 - 0.55 * t ** 1.6) * (0.80 if soft else 1.0)
        lean = 40 * t * t                                         # the head hangs over the wind
        L, B2 = long * size, wide * size
        m = 9
        out = []
        for i in range(m + 1):                                    # blunt nose, long tail
            a = i / m
            x = a ** 1.5
            y = 1.32 * (math.sqrt(max(0, x)) - x) * 1.55
            out.append((x * L - 0.36 * L - lean, y * B2))
        hue = (B, W.BLUE, C, A, W.BLUE, C)[g % 6] if not soft else W.BLUE
        for i in range(m):
            (x0, y0), (x1, y1) = out[i], out[i + 1]
            for z in (-1, 1):
                p = d * (G0 + step * (g + 0.5)) + v * (x0 + x1) / 2 + s * z * (y0 + y1) / 2
                if np.linalg.norm(p) > 1100:
                    continue
                e = v * (x1 - x0) + s * z * (y1 - y0)
                n = np.cross(d, e)
                w.plate(p, n, e, (step * 0.90, 15, np.linalg.norm(e) * 0.97), hue)
        if g == courses - 1 or g % 3 == 0:                        # a shelf, or the top
            for i in range(5):
                a = (i + 0.7) / 5.6
                x = a ** 1.5
                y = 1.32 * (math.sqrt(x) - x) * 1.55
                p = d * (G0 + step * (g + 0.96)) + v * (x * L - 0.36 * L - lean)
                if np.linalg.norm(p) < 1100:
                    w.plate(p, d, v, (max(16, 1.9 * y * B2), 10, L / 5.6), hue if g == courses - 1 else W.BLUE)
    if k % 2 == 0:
        for z in (-1, 1):
            p = d * (G0 + 3) + s * z * (wide * 0.9 + 24) + v * 40
            w.sow(W.unit(p) * (G0 + 3), W.unit(p), (W.BED, W.CLIMB, W.LEDGE)[(k // 2 + (z > 0)) % 3])


def wind(w):
    """Sand on the move: lines that part for each rock and close again behind it."""
    w.part = "sand"
    for j in range(26):
        lat = -1.18 + 2.36 * j / 25
        n = round(math.tau * math.cos(lat) * 520 / 58)
        last = None
        for i in range(n + 1):
            q = math.tau * i / n
            push, up = 0.0, 0.0
            for Q, L, long, wide, tall in SHIPS:
                dq = ((q - Q + math.pi) % math.tau - math.pi) * math.cos(L) * 500
                dl = (lat - L) * 500
                near = math.exp(-(dq / (long * 0.55)) ** 2)
                push += near * (1 if dl >= 0 else -1) * max(0, wide * 1.05 - abs(dl)) / 500
            p = place(q, lat + push, G0 + 30 + 16 * math.sin(5 * q + 2 * j))
            if last is not None and (i + j) % 9 > 1:
                v = p - last
                w.plate((p + last) / 2, p, v, (12, 7, np.linalg.norm(v) * 0.92), A if j % 3 else W.BLUE)
            last = p


def cast(w):
    """People, for the size; and what the rocks are looking at, which is a kite."""
    w.part = "people"
    for k in range(9):
        q, lat, long, wide, tall = SHIPS[(4 * k + 1) % len(SHIPS)]
        d = place(q - 0.40 / max(0.5, math.cos(lat)), lat + 0.03, 1)
        v = W.unit(place(q, lat, 1) - d)
        person(w, d * (G0 + 5), d, v if k % 2 else -v, (A, B, C)[k % 3], (C, A, B)[k % 3], ((0.4, 2.6), (0.3, 0.3), (1.4, 1.2))[k % 3], 1.0)
        if k == 3:
            w.part = "kite"
            c = d * 930 + v * 210
            s = np.cross(d, v)
            u = W.unit(d - v * 0.7)
            for x in (-1, 1):
                w.plate(c + s * x * 27 + u * 20, np.cross(u, s) , u + s * x * -0.9, (46, 6, 62), C)
                w.plate(c + s * x * 23 - u * 38, np.cross(u, s) , u + s * x * 0.55, (40, 6, 80), B)
            for g in range(11):
                w.plate(c - u * (92 + 27 * g) + s * 17 * math.sin(1.1 * g), s, u, (19 if g % 2 else 6, 5, 23), A if g % 2 else C)
            for g in range(12):
                a = d * (G0 + 105) + (c - d * (G0 + 105)) * (g + 0.5) / 12
                w.plate(a, s, c - d * (G0 + 105), (4, 4, 40), W.BLUE)
            w.part = "people"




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
    """Sand, in ripples that lie across the wind."""
    def hue(lat, q):
        return ((C, 5) if (int(q / (math.tau / 60)) + int(3 * math.sin(4 * lat))) % 4 == 0 and abs(lat) < 1.25 else (W.BLUE, 0))
    ball(w, 40, 13, hue)


def build(w):
    cast(w)
    for k in range(len(SHIPS)):
        ship(w, k)
    wind(w)
    core(w)
    land.first(w, "people", "kite", "rock", "sand", "core")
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




def fly(q, lat, r, q2, lat2, r2, fov):
    return look(place(q, lat, r), place(q2, lat2, r2), fov, place(q, lat, 1))


SHOTS = {
    "whole": look(Y * 520 - Z * 960 + X * 130, X * 0, 112, Y),
    "down": fly(0.1, 0.0, 620, 0.9, 0.02, 600, 106),
    "up": fly(2.4, 0.40, 600, 1.7, 0.38, 640, 104),
    "over": fly(3.6, -0.40, 1000, 4.4, -0.3, 640, 104),
    "nose": fly(SHIPS[9][0] - 0.62, SHIPS[9][1] + 0.05, 590, SHIPS[9][0], SHIPS[9][1], 680, 92),
    "low": fly(5.0, 0.0, 520, 5.7, 0.05, 560, 108),
}
PARTS = {"nucleus": "Sails", "membrane": "Strata", "cytoplasm": ("Millers", "streams"), "sky": "Everythingup"}
FLORA = [
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hymenocera", "Space", 4), ("SpanishDancer", "Charge", 4), ("Uca", "Time", 4), ("SlipperLobster", "Mass", 4), ("Solaster", "Time", 4))]
HIVES = []
