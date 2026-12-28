"""It was on the tip of my tongue.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itwasmilk"
SEED = 2699
NAME = "It Was Milk"
DESCRIPTION = "There was one thing to remember, so it was written on a note and stuck where it could not be missed. Then there was another note to say where that one was, and another to say where that was. Now they go all the way round the sky in a long line, each one curling up a little at the bottom, and every one has an arrow on it pointing to the next. There are a good many more on the core that have got nothing to do with it. Follow the arrows. The last one has a picture on it of a bottle of milk."
ORIGIN = {
    "maker": "somebody with a very good system",
    "today": "things here find their way by smell and by light and never write it down",
    "needs": "a pad of notes, a pen on a string, and a shop that is still open",
}
G0 = 456.0
H = W.frame([0.20, -0.70, 0.68], [0.86, 0.48, 0.24])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
N = 33


def way(t):
    """From the floor beside the desk, round and round, to the shop."""
    a = math.tau * 2.35 * t
    lat = -1.02 + 2.0 * t
    r = 600 + 230 * math.sin(math.pi * min(1.0, t * 1.5) / 2) + 55 * math.sin(3 * a)
    return ((X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + Y * math.sin(lat)) * r


def even(n):
    m = 1600
    q = [way(i / m) for i in range(m + 1)]
    d = np.concatenate([[0], np.cumsum([np.linalg.norm(q[i + 1] - q[i]) for i in range(m)])])
    return [float(np.interp(d[-1] * i / (n - 1), d, np.arange(m + 1) / m)) for i in range(n)]


T = even(N)


def note(w, c, n, up, size, hue):
    """Stuck along the top, and curling away at the bottom; returns the way to a place on the front."""
    s = np.cross(up, -n)
    bow = lambda y: 0.0 if y > 0 else 0.9 * size * (y / size) ** 2 * 1.4
    w.part = "note"
    for j in range(4):
        y = (1.5 - j) / 4 * size
        slope = 0.0 if y > 0 else 2.52 * y / size
        for i in range(3):
            w.plate(c + s * (i - 1) * size / 3 + up * y + n * bow(y), W.unit(n - up * slope), up, (size / 3 * 0.94, 7, size / 4 * 0.97), hue)
    def on(x, y):
        slope = 0.0 if y > 0 else 2.52 * y / size
        return c + s * x + up * y + n * bow(y) + W.unit(n - up * slope) * 11, W.unit(n - up * slope)
    return on, s


def trail(w):
    for k, t in enumerate(T):
        c = way(t)
        d = W.unit(c)
        last = k == N - 1
        size = 270 if last else 150 + 14 * (k % 3)
        n = d
        up = W.unit(np.cross(d, np.cross(Y, d)) + W.unit(np.cross(Y, d)) * 0.12 * math.sin(2.2 * k))
        up = W.unit(up - n * (up @ n))
        hue = (C, A)[k % 2] if not last else C
        on, s = note(w, c, n, up, size, hue)
        if last:
            w.part = "milk"
            for y, wide in ((92, 44), (68, 36), (44, 58), (20, 84), (-4, 92), (-28, 92), (-52, 92), (-76, 92)):
                p, m = on(0, y)
                w.plate(p, m, s, (22, 9, wide), W.BLUE if y < 50 else B)
            for x in (-26, 0, 26):
                p, m = on(x, -40)
                w.plate(p + m * 9, m, s, (17, 8, 19), B)
            continue
        v = way(T[k + 1]) - c                                    # the arrow, on the front and through on the back
        a = np.array([v @ s, v @ up])
        a = a / np.linalg.norm(a)
        b = np.array([-a[1], a[0]])
        w.part = "arrow"
        for i in range(4):
            q = a * (-46 + 25 * i)
            p, m = on(*q)
            w.plate(p, m, s * a[0] + up * a[1], (19, 8, 24), B)
        for z in (-1, 1):
            for i in range(3):
                q = a * (52 - 17 * i) + b * z * (7 + 17 * i)
                p, m = on(*q)
                g = a * -1 + b * z
                w.plate(p, m, s * g[0] + up * g[1], (17, 8, 24), B)


def rest(w):
    """All the other things, on the core."""
    desk = W.unit(way(0))
    for k, o in enumerate(W.fibonacci(92)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        d = W.unit(d + 0.06 * np.array([math.sin(5 * k), math.sin(3 * k + 1), math.cos(4 * k)]))
        if d @ desk > 0.93:
            continue
        up = W.unit(np.cross(d, np.cross(Y + X * 0.1, d)))
        s = np.cross(up, -d)
        a = 0.4 * math.sin(3.1 * k)
        up, s = up * math.cos(a) + s * math.sin(a), s * math.cos(a) - up * math.sin(a)
        size = 74 + 10 * (k % 3)
        hue = (A, C, B, W.BLUE)[k % 4]
        w.part = "other"
        for j in range(2):
            w.plate(d * (G0 + 9 + 13 * j) + up * size * (0.25 - 0.5 * j), W.unit(d + up * 0.42 * j), up, (size, 7, size * 0.49), hue)
        w.part = "scribble"
        ink = B if hue != B else C
        for j in range(2 + k % 2):
            long = size * (0.68, 0.50, 0.60)[(j + k) % 3]
            y = size * (0.32 - 0.24 * j)
            w.plate(d * (G0 + 18 + 7 * (y < 0)) + up * y - s * (size * 0.36 - long / 2), d, s, (7, 6, long), ink)


def desk(w):
    w.part = "people"
    d = W.unit(way(0))
    f = W.unit(way(0.02) - way(0))
    f = W.unit(f - d * (f @ d))
    e = W.unit(d * G0 - f * 150)
    g = W.unit(f - e * (f @ e))
    person(w, e * (G0 - 4), e, g, A, C, (1.5, 2.55), 2.2)
    s = np.cross(e, g)
    c = e * (G0 - 4)
    w.plate(c + (e * 116 - s * 24 + g * 4) * 2.2, s, W.unit(e + s * 0.3), (6, 6, 10), B)
    w.part = "desk"
    for i in range(3):
        w.plate(c + e * 88 + g * 150 + s * (i - 1) * 62, e, g, (59, 12, 96), B)
    for z in (-1, 1):
        for q in (-1, 1):
            w.plate(c + e * 42 + g * (150 + q * 38) + s * z * 80, s, e, (13, 13, 78), B)
    for i in range(7):                                           # the pad
        w.plate(c + e * (100 + 7 * i) + g * 150 - s * 40, e, W.unit(g + s * 0.1 * math.sin(3 * i)), (46, 5.5, 46), C if i % 2 else A)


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
    desk(w)
    trail(w)
    rest(w)
    core(w)
    land.first(w, "people", "desk", "milk", "arrow", "note", "scribble", "other", "core")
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


def by(k, side, up, back, fov=90):
    c, e = way(T[k]), way(T[min(N - 1, k + 1)])
    d = W.unit(c)
    v = W.unit(e - c)
    return look(c + d * up + np.cross(d, v) * side - v * back, c + v * 60, fov, d)


E = W.unit(way(1.0))
SHOTS = {
    "whole": look(W.unit(X + Y * 0.2 - Z * 0.4) * 1130, X * 0, 92, Y),
    "arrows": by(14, 60, 300, 260, 94),
    "along": by(20, -160, 170, 240, 98),
    "milk": look(E * (np.linalg.norm(way(1.0)) + 290), E * 700, 78, W.unit(np.cross(E, np.cross(Y, E)))),
    "desk": look(W.unit(way(0)) * 700 + W.unit(np.cross(way(0), Y)) * 330, W.unit(way(0)) * 530, 92, W.unit(way(0))),
    "core": look(W.unit(Z + Y * 0.2) * 720, Z * 460, 98, Y),
}
PARTS = {"nucleus": "Splash", "membrane": "Withastraw", "cytoplasm": ("Lastofafly", "streams"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Space", 5), ("Firefly", "Charge", 4), ("Swallow", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
