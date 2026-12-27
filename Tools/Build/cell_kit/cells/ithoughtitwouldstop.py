"""Sick bags are at the bottom of the hill.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "ithoughtitwouldstop"
SEED = 2617
NAME = "I Thought It Would Stop at the Bottom"
DESCRIPTION = "The idea is that you get inside a big clear ball and somebody pushes you down a hill. The core is the hill, and it is round, so there is no bottom. Eleven balls are rolling, and the people inside them are the right way up, or on their side, or on their heads, or have given up. Each has left a flat path behind it in the grass and most of the paths have been round more than once. The person who does the pushing is standing at the top with another ball ready and has not noticed. Fly along the paths and through a ball if you can get in."
ORIGIN = {
    "maker": "a farmer with a hill and a good idea",
    "today": "things here do roll for ever, but nobody is ever inside them",
    "needs": "a ball, a push, and no lunch",
}
G0 = 456.0
H = W.frame([0.52, -0.20, 0.83], [0.36, 0.92, 0.00])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
N = 11
SIZE = 128.0


def road(k, a):
    """Where ball k is on its way round, at angle a: (out from the core, along)."""
    n = W.unit(X * math.sin(1.9 * k + 0.4) + Z * math.cos(2.6 * k) + Y * (0.9 * math.sin(3.1 * k + 1)))
    s, f = W.tangent_pair(n)
    fn = lambda q: W.unit(s * math.cos(q) + f * math.sin(q) + n * (0.34 * math.sin(2 * q + k)))
    return fn(a), W.unit(fn(a + 0.01) - fn(a - 0.01))


def spread():
    """Places for the balls that keep clear of each other."""
    out = []
    for k in range(N):
        best = max((min([np.linalg.norm(road(k, q)[0] - o) for o in out] + [np.linalg.norm(road(k, q)[0] - Y)]), q) for q in np.linspace(0, math.tau, 48, endpoint=False))
        out.append(road(k, best[1])[0])
        yield best[1]


AT = list(spread())


def zorb(w, c, u, f, hue, turn):
    """Two hoops each way and a skin of small patches: you can see in."""
    s = np.cross(u, f)
    v, n = u * math.cos(turn) + f * math.sin(turn), f * math.cos(turn) - u * math.sin(turn)
    w.part = "ball"
    for a, b, o in ((s, v, n), (v, n, s), (n, s, v)):
        for off in (-0.40, 0.40) if o is not s else (-0.62, 0.0, 0.62):
            q = SIZE * math.sqrt(1 - off * off)
            m = round(math.tau * q / 34)
            for i in range(m):
                e = math.tau * (i + 0.5) / m
                d = (a * math.cos(e) + b * math.sin(e)) * q + o * off * SIZE
                w.plate(c + d, W.unit(d), b * math.cos(e) - a * math.sin(e), (15, 8, math.tau * q / m * 0.93), hue)


def riders(w):
    for k in range(N):
        d, v = road(k, AT[k])
        c = d * (G0 + SIZE + 14)
        hue = (A, B, C)[k % 3]
        turn = (0.1, 1.5, 3.1, 4.4, 2.2)[k % 5]
        zorb(w, c, d, v, hue, turn)
        w.part = "people"
        s = np.cross(d, v)
        up, f = d * math.cos(turn) + v * math.sin(turn), v * math.cos(turn) - d * math.sin(turn)
        K = 1.42
        two, hat = (B, C, A)[k % 3], (C, A, B)[k % 3]
        P = lambda a, b, h: c + (s * a + f * b + up * h) * K
        w.plate(P(0, 0, 0), f, up, (28 * K, 16 * K, 32 * K), two)
        w.plate(P(0, 0, 27), f, up, (18 * K, 18 * K, 18 * K), W.BLUE)
        w.plate(P(0, 0, 40), up, f, (23 * K, 7 * K, 24 * K), hat)
        for z in (-1, 1):                                        # holding on with everything
            w.plate(P(z * 31, 0, 28), f, W.unit(s * z + up * 0.9), (8 * K, 8 * K, 40 * K), two)
            w.plate(P(z * 21, 0, -36), f, W.unit(s * z * 0.7 - up), (12 * K, 12 * K, 42 * K), W.BLUE)


def paths(w):
    """The grass it has rolled flat."""
    w.part = "path"
    for k in range(N):
        hue = (A, B, C)[k % 3]
        n = 44
        for i in range(n):
            a = AT[k] - 0.22 - 4.6 * i / n
            d, v = road(k, a)
            wide = 58 if i < 30 else 40
            w.plate(d * (G0 + 5), d, v, (wide, 9, 4.6 / n * G0 * 1.04), hue)


def grass(w):
    """Everything that has not been rolled on, blowing one way."""
    w.part = "grass"
    lanes = [road(k, AT[k] - 0.22 - 4.6 * i / 44)[0] for k in range(N) for i in range(44)]
    lanes = np.array(lanes)
    balls = np.array([road(k, AT[k])[0] for k in range(N)])
    for i, o in enumerate(W.fibonacci(620)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        if (lanes @ d).max() > math.cos(0.115) or (balls @ d).max() > math.cos(0.12) or d @ Y > 0.93:
            continue
        s, f = W.tangent_pair(d)
        b = W.unit(np.cross(d, Y + X * 0.2))
        for z in (-1, 1):
            t = W.unit(d + b * (0.45 + 0.25 * math.sin(4 * d @ X)) + np.cross(d, b) * z * 0.28)
            w.plate(d * (G0 + 1) + t * 24 + np.cross(d, b) * z * 8, np.cross(t, b), t, (9, 5, 44), W.BLUE if i % 4 else A)


def pusher(w):
    K = 2.0
    s, f = W.tangent_pair(Y)
    w.part = "people"
    d = W.unit(Y * G0 - f * 95)
    person(w, d * (G0 - 4), d, f, C, B, (1.6, 1.6), K)
    e = W.unit(Y * G0 + f * 120)
    zorb(w, e * (G0 + SIZE + 14), e, f, B, 0.5)
    for i in range(3):                                           # and the people who have paid
        d = W.unit(Y * G0 - f * (215 + 80 * i) + s * 30 * (-1) ** i)
        person(w, d * (G0 - 4), d, f, (A, B, C)[i], (B, C, A)[i], ((0.3, 0.3), (0.3, 1.5), (2.2, 0.3))[i], K)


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
    riders(w)
    pusher(w)
    paths(w)
    core(w)
    grass(w)
    land.first(w, "people", "ball", "path", "core", "grass")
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


def by(k, back, side, up, fov=90):
    d, v = road(k, AT[k])
    c = d * (G0 + SIZE)
    return look(c - v * back + np.cross(d, v) * side + d * up, c, fov, d)


SHOTS = {
    "whole": look(W.unit(Y + X * 0.8 + Z * 0.3) * 1080, X * 0, 90, Y),
    "ball": by(2, 270, 160, 90, 84),
    "path": by(5, 430, -60, 170),
    "top": look(Y * 830 + X * 330, Y * 540, 90, Y),
    "inside": by(7, 230, -210, 40, 86),
    "grass": by(9, 560, 220, -30, 94),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Canopy", "cytoplasm": ("Samara", "streams"), "sky": "Lanternroom"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Hare", "Time", 4), ("Firefly", "Charge", 4), ("Ram", "Mass", 3))]
HIVES = []
