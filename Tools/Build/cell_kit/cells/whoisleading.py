"""One, two, three, and kick.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "whoisleading"
SEED = 2579
NAME = "Who Is Leading This"
DESCRIPTION = "Everybody at the party has joined the back of the line, hands on the shoulders of whoever is in front, and it has gone out of the door, over the hills and all the way round the core. Then the person at the front saw a back going past and took hold of it. So now there is no front, and no back, and it cannot stop. Every fourth step they all kick. One person has sat down on the edge for a minute. Fly along beside them and see if you can find where it starts."
ORIGIN = {
    "maker": "somebody's uncle, at a wedding",
    "today": "things here have always followed whatever is in front of them",
    "needs": "a tune that everybody knows, and shoulders",
}
G0 = 456.0
H = W.frame([0.56, 0.22, 0.80], [-0.10, 0.97, -0.20])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
MID, WAVE, LOBES = 775.0, 205.0, 4


def line(t):
    """(place on the floor of the line, up, along) at t of the way round."""
    def p(t):
        a, b = math.tau * t, math.tau * t * LOBES
        g = X * math.cos(a) + Z * math.sin(a)
        return g * (MID + WAVE * math.cos(b)) + Y * WAVE * 1.45 * math.sin(b), g * math.cos(b) * 1.0 + Y * math.sin(b)
    c, u = p(t)
    v = W.unit(p(t + 1e-4)[0] - p(t - 1e-4)[0])
    u = -W.unit(u - v * (u @ v))                                 # heads in, so that they can all see each other
    return c, u, v


def even(n):
    """n places at the same distance apart."""
    m = 2400
    q = [line(i / m)[0] for i in range(m + 1)]
    d = np.concatenate([[0], np.cumsum([np.linalg.norm(q[i + 1] - q[i]) for i in range(m)])])
    return [float(np.interp(d[-1] * i / n, d, np.arange(m + 1) / m)) for i in range(n)], d[-1]


def dancer(w, c, u, f, hue, hat, K, kick, side):
    s = np.cross(u, f)
    P = lambda a, b, h: c + (s * a + f * b + u * h) * K
    for z in (-1, 1):
        if kick and z == side:
            v = W.unit(s * z * 1.1 - u * 0.25 + f * 0.1)
            w.plate(P(z * 9, 0, 40) + v * 21 * K, f, v, (12 * K, 12 * K, 42 * K), W.BLUE)
            w.plate(P(z * 9, 0, 40) + v * 46 * K + f * 5 * K, f, v, (13 * K, 20 * K, 9 * K), hat)
        else:
            w.plate(P(z * 8, 0, 20), f, u, (12 * K, 13 * K, 38 * K), W.BLUE)
        w.plate(P(z * 17, 20, 71), s, f, (8 * K, 8 * K, 40 * K), hue)
    w.plate(P(0, 0, 55), f, u, (26 * K, 16 * K, 30 * K), hue)
    w.plate(P(0, 1, 82), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    for j in range(3):
        w.plate(P(0, 0, 96 + 11 * j), f, u, ((22 - 7 * j) * K, (20 - 6 * j) * K, 10 * K), hat)


def party(w):
    K = 1.62
    n = 100
    ts, long = even(n)
    w.part = "people"
    for i, t in enumerate(ts):
        c, u, f = line(t)
        dancer(w, c + u * 8, u, f, (A, B, C)[i % 3], (B, C, A)[i % 3], K, i % 4 == 0, 1 if i % 8 else -1)
    c, u, f = line(0.387)                                        # having a sit down
    s = np.cross(u, f)
    c = c + s * 112
    P = lambda a, b, h: c + (f * a + s * b + u * h) * K
    w.plate(P(0, 0, 22), s, u, (28 * K, 16 * K, 32 * K), B)
    w.plate(P(0, 0, 50), s, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, 0, 64), u, s, (24 * K, 8 * K, 24 * K), C)
    for z in (-1, 1):
        w.plate(P(z * 8, 22, 9), u, s, (12 * K, 12 * K, 30 * K), W.BLUE)
        w.plate(P(z * 8, 36, -9), s, u, (11 * K, 11 * K, 26 * K), W.BLUE)
        w.plate(P(z * 19, 6, 20), f, W.unit(u - s * 0.8), (8 * K, 8 * K, 28 * K), B)


def floor(w):
    n = 176
    ts, long = even(n)
    for i, t in enumerate(ts):
        c, u, f = line(t)
        s = np.cross(u, f)
        for j in range(5):
            w.part = "edge" if j in (0, 4) else "floor"
            w.plate(c + s * (j - 2) * 51, u, f, (48, 11, long / n * 0.95), (A, B, C)[i // 8 % 3] if j in (0, 4) else W.BLUE)
        if i % 9 == 4:
            w.sow(c - u * 8, -u, (W.BED, W.LEDGE)[i % 2])


def streamers(w):
    """Curls of paper, thrown from one side of the line to the other."""
    w.part = "streamer"
    for k in range(16):
        t = (k + 0.5) / 16
        c, u, f = line(t)
        s = np.cross(u, f)
        z = 1 if k % 2 else -1
        fn = lambda x: c + u * (205 + 60 * math.sin(math.pi * x)) + f * (x - 0.5) * 300 + (s * math.cos(9 * x + k) + u * math.sin(9 * x + k)) * 34 + s * z * 70 * (x - 0.5)
        m = 15
        for i in range(m):
            p0, p1 = fn(i / m), fn((i + 1) / m)
            w.plate((p0 + p1) / 2, u, p1 - p0, (16, 6, np.linalg.norm(p1 - p0) * 0.93), (A, B, C)[k % 3])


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
    """The top of the cake, with as many candles as anybody could find."""
    def hue(lat, q):
        a = abs(lat)
        drip = 0.44 + 0.16 * abs(math.cos(7 * q))
        if a > drip:
            return C, 7
        return ((B, 3) if a < 0.07 else (W.BLUE, 0))
    ball(w, 34, 14, hue)
    w.part = "candle"
    for i, d in enumerate(W.fibonacci(46)):
        d = X * d[0] + Y * d[1] + Z * d[2]
        if abs(d @ Y) < 0.72:
            continue
        s, f = W.tangent_pair(d)
        for j in range(3):
            w.plate(d * (G0 + 12 + 25 * j), s, d, (17, 17, 23), (A, B)[i % 2] if j != 1 else W.BLUE)
        for j in range(2):
            w.plate(d * (G0 + 84 + 14 * j), s, d, (15 - 6 * j, 15 - 6 * j, 13), C)


def build(w):
    party(w)
    core(w)
    streamers(w)
    floor(w)
    land.first(w, "people", "candle", "core", "streamer", "edge", "floor")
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


L = [line(t) for t in (0.0, 0.125, 0.30, 0.387, 0.60, 0.85)]
SHOTS = {
    "whole": look(Y * 960 + X * 330, Y * 0 + X * 30, 98, Z),
    "beside": look(L[1][0] + L[1][1] * 210 + np.cross(L[1][1], L[1][2]) * 250, L[1][0] + L[1][2] * 170 + L[1][1] * 80, 92, L[1][1]),
    "over": look(L[2][0] + L[2][1] * 330 - L[2][2] * 260, L[2][0] + L[2][2] * 200, 96, L[2][1]),
    "sitting": look(L[3][0] + np.cross(L[3][1], L[3][2]) * 330 + L[3][1] * 150, L[3][0] + L[3][1] * 60, 84, L[3][1]),
    "far": look(X * 960 + Y * 420, -X * 200, 96, Y),
    "cake": look(Y * 760 + Z * 400, Y * 420, 90, Z),
}
PARTS = {"nucleus": "Masks", "membrane": "Cupfinal", "cytoplasm": ("Sweethearts", "clumps"), "sky": "Spiral"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Charge", 5), ("Swallow", "Space", 5), ("Hare", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
