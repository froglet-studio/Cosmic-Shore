"""Marbled paper, at the moment that it is lifted off the bath.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "donotwobble"
SEED = 3182
NAME = "Lift It Straight Up, and Do Not Wobble"
DESCRIPTION = "You float the colours on a bath of something like thin jelly, in drops, and they spread and push each other but they will not mix. Then you draw a stick through them, up and down, up and down, and after that a comb, once, the whole way across. Then you lay a sheet of paper on the top, and it takes all of it, at once, for ever, and there is never another one the same. This one is coming off now. It goes right up round the room, wet side in, so you can fly along the inside and look. Two people have a corner each. One of them wants to sneeze."
ORIGIN = {
    "maker": "a bookbinder with a bath and a comb",
    "today": "colours that will lie side by side but not on top",
    "needs": "a sheet as wide as the pattern and no wobbling",
}
G0 = 456.0
H = W.frame([0.22, 0.42, 0.88], [-0.24, 0.89, -0.38])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

LONG = 5.35
HALF = 470.0


def sheet(t, y):
    """t from 0, still flat on the bath, to 1, up at the hands; y across it."""
    q = -LONG * t + 0.9
    r = 545 + 480 * t ** 0.9 + 22 * math.sin(9 * t + 0.004 * y)
    y = y * (1 - 0.10 * t) + 60 * math.sin(4 * t)
    lift = 0.00016 * y * y * (1 - t)
    r = math.sqrt(max(r * r - y * y * 0.55, 380 ** 2)) + lift * 0.0
    return X * math.cos(q) * r + Z * math.sin(q) * r + Y * y


def pattern(a, y):
    """Drops, drawn one way with a stick and then across with a comb."""
    tooth = 940.0 / 4
    c = ((y + 4700) % tooth) / tooth - 0.5
    a = a + 235 * (1 - abs(2 * c)) ** 1.2                         # each tooth drags the colours after it
    a = a + 40 * math.sin(a / 640.0)
    return int(a // 178) % 6


def paper(w):
    w.part = "paper"
    n, m = 118, 23
    for i in range(n):
        t, t2 = i / n, (i + 1) / n
        for j in range(m):
            y, y2 = HALF * (2 * j / m - 1), HALF * (2 * (j + 1) / m - 1)
            a, b, c, d = sheet(t, y), sheet(t2, y), sheet(t, y2), sheet(t2, y2)
            v, s = (b + d - a - c) / 2, (c + d - a - b) / 2
            mid = (a + b + c + d) / 4
            r = np.linalg.norm(mid)
            if r < G0 + 26 or r > 1110:
                continue
            k = pattern(i * 38.0, (y + y2) / 2)
            hue = (A, W.BLUE, C, B, W.BLUE, C)[k]
            w.plate(mid, np.cross(v, s), v, (np.linalg.norm(s) * 0.965, 7, np.linalg.norm(v) * 0.965), hue)


def hands(w):
    """Two people with a corner each, and pegs."""
    for z in (-1, 1):
        c = sheet(1.0, HALF * 0.86 * z)
        v = W.unit(sheet(1.0, HALF * 0.86 * z) - sheet(0.97, HALF * 0.86 * z))
        w.part = "peg"
        for g in (-1, 1):
            w.plate(c + np.cross(v, Y) * 11 * g + v * 6, np.cross(v, Y), v, (26, 9, 62), C)
        w.part = "people"
        u = Y
        f = -v
        s = np.cross(u, f)
        person(w, c + v * 52 - Y * 96, u, f, (B, A)[z > 0], C, (1.7, 1.7), 1.75)
    w.part = "drip"
    for k in range(15):
        t = 0.12 + 0.84 * ((k * 0.618) % 1)
        p = sheet(t, -HALF) - Y * (16 + 34 * (k % 3))
        for g in range(3):
            w.plate(p - Y * 17 * g, X, Y, (14 - 3 * g, 14 - 3 * g, 18), (A, B, C)[k % 3])


def tools(w):
    """The comb, the stick, and pots of colour, standing on the bench."""
    d = W.unit(X * math.cos(2.6) + Z * math.sin(2.6) + Y * 0.55)
    s, f = W.tangent_pair(d)
    w.part = "comb"
    for g in range(9):
        w.plate(d * (G0 + 62) + s * (g - 4) * 31, d, s, (26, 17, 29), C)
        w.plate(d * (G0 + 30) + s * (g - 4) * 31, s, d, (9, 9, 46), B)
    w.part = "pot"
    for k in range(9):
        q = 2.0 + 0.32 * k
        d = W.unit(X * math.cos(q) + Z * math.sin(q) + Y * (0.05 if k % 2 else -0.36))
        s, f = W.tangent_pair(d)
        hue = (A, B, C)[k % 3]
        for g in range(3):
            for j in range(9):
                a = math.tau * j / 9
                o = s * math.cos(a) + f * math.sin(a)
                w.plate(d * (G0 + 15 + 27 * g) + o * 31, o, d, (20, 8, 25), W.BLUE if g != 1 else hue)
        for j in range(5):
            a = math.tau * j / 5
            o = s * math.cos(a) + f * math.sin(a)
            w.plate(d * (G0 + 66) + o * 13, d, o, (18, 8, 22), hue)
        w.plate(d * (G0 + 112) + s * 12, f, d + s * 0.4, (8, 8, 92), C if hue != C else B)
        w.plate(d * (G0 + 70) + s * -7, f, d + s * 0.4, (17, 13, 26), hue)
    w.part = "people"
    for k in range(5):
        q = 1.75 + 0.42 * k
        d = W.unit(X * math.cos(q) + Z * math.sin(q) + Y * (-0.62 if k % 2 else 0.95))
        aim = X * math.cos(q + 2) + Z * math.sin(q + 2)
        person(w, d * (G0 + 4), d, aim, (A, B, C)[k % 3], (B, C, A)[k % 3], ((0.4, 0.4), (2.5, 0.4), (1.3, 1.3))[k % 3], 1.15)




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    """The bath, with what the paper has left behind on it."""
    def hue(lat, q):
        k = pattern(q * G0, lat * G0)
        away = ((0.9 - q) % math.tau) / LONG
        if k in (0, 3) and away > 0.12 and abs(lat) < 0.9:
            return ((A, 0, 0, B)[k] if int(q * 20) % 2 else W.BLUE), 2
        return W.BLUE, 0
    ball(w, 38, 12, hue)


def build(w):
    hands(w)
    tools(w)
    paper(w)
    core(w)
    land.first(w, "people", "peg", "comb", "pot", "drip", "paper", "core")
    beds(w, G0 - 4)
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




def wet(t, y, back, t2, y2, back2, fov):
    f = lambda t, y, k: sheet(t, y) * (1 - k / np.linalg.norm(sheet(t, y)))
    return look(f(t, y, back), f(t2, y2, back2), fov, Y)


SHOTS = {
    "whole": look(Y * 780 + sheet(0.42, 0) * 0.86, sheet(0.62, -60) * 0.45, 110, Y),
    "along": wet(0.36, 0, 150, 0.60, 40, 60, 106),
    "close": wet(0.62, -160, 200, 0.74, 60, 0, 96),
    "hands": wet(0.80, 40, 190, 1.0, 60, 20, 98),
    "bench": look(X * math.cos(2.2) * 760 + Z * math.sin(2.2) * 760 + Y * 420, X * math.cos(2.7) * 470 + Z * math.sin(2.7) * 470 + Y * 120, 98, Y),
    "under": look(sheet(0.7, 0) * 0.55 - Y * 760, sheet(0.55, -200) * 0.8, 108, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Veins", "cytoplasm": ("Drop", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
