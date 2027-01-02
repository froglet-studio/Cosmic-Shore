"""A ladder that is slipping down a wall, at every moment of it at once.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theladderis"
SEED = 3600
NAME = "Do Not Look Now, but the Ladder Is Slipping"
DESCRIPTION = "The top of it is going down the wall, and the bottom of it is going out along the floor. It does not take long. But if you draw it all the way down, a ladder for each moment, one on top of another, then all those straight ladders make a curve, a very good one, with four points, and there is no curve in it anywhere. And there is a man half way up, with a tin of paint. You would think that he comes down in some terrible way. In fact he goes round a perfect quarter of a circle, quite smoothly, still holding the brush. He always wanted to say so afterwards, but nobody ever asked him about that part. There are twelve ladders. Fly under them, where the curve is."
ORIGIN = {
    "maker": "a wet floor",
    "today": "one end down the wall, and the other end out along the floor",
    "needs": "somebody shouting up that it is slipping",
}
G0 = 456.0
H = W.frame([0.42, 0.62, 0.66], [0.80, 0.18, -0.57])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


CUT = ("ladder0", "ladder1", "ladder2")   # the ball is in the way of the ones that are nearly up or nearly down
LONG = 1062.0                     # the ladder, and it just clears the ball at half way
FALLS = 12                        # moments of each fall
AXES = (X, Y, Z)
# which wall, which floor, and the way that the ladder is wide
CORNERS = [(AXES[i] * a, AXES[(i + 1) % 3] * b, AXES[(i + 2) % 3]) for i in range(3) for a in (-1, 1) for b in (-1, 1)]


def ladder(up, out, turn):
    """Where the two ends are, for how far it has slipped."""
    return up * LONG * math.cos(turn), out * LONG * math.sin(turn)


def ladders(w):
    for k, (up, out, side) in enumerate(CORNERS):
        hue = (A, B, C)[k // 4]
        w.part = "ladder%d" % (k // 4)
        for i in range(FALLS):
            turn = math.pi / 2 * (i + 0.5) / FALLS
            a, b = ladder(up, out, turn)
            f = W.unit(b - a)
            n = np.cross(f, side)
            wide = 23
            m = 15
            for j in range(m):
                g = (j + 0.5) / m
                p = a + (b - a) * g
                if np.linalg.norm(p) > 1040:
                    continue
                if i in (0, FALLS - 1) or i % 3 == 1:             # some of them with their rungs, and the rest as one long board
                    for z in (-1, 1):
                        w.plate(p + side * z * wide, n, f, (10, 10, LONG / m * 0.98), hue)
                    w.plate(p, n, side, (9, 8, 2 * wide - 10), W.BLUE)
                else:
                    w.plate(p, n, f, (17, 7, LONG / m * 0.97), hue if i % 3 else W.BLUE)


def arcs(w):
    """The way that the man half way up goes: a quarter of a circle, in every corner."""
    w.part = "arc"
    for k, (up, out, side) in enumerate(CORNERS):
        hue = (B, C, A)[k // 4]
        n = 16
        for z in (-1, 1):
            for i in range(n):
                q = math.pi / 2 * (i + 0.5) / n
                e = up * math.cos(q) + out * math.sin(q)
                w.plate(e * (LONG / 2 - 14) + side * z * 58, e, out * math.cos(q) - up * math.sin(q), (22, 8, math.pi / 2 * LONG / 2 / n * 0.9), hue)


def man(w):
    """Half way up, at a moment of each fall, and quite calm."""
    for k, (up, out, side) in enumerate(CORNERS):
        q = (0.32, 0.62, 0.95, 1.2)[k % 4]
        e = up * math.cos(q) + out * math.sin(q)
        p = e * (LONG / 2 + 26)
        w.part = "people"
        person(w, p, e, side * (1 if k % 2 else -1), (B, C, A)[k // 4], (C, A, B)[k // 4], (2.5, 1.2) if k % 3 else (2.8, 2.8), 0.85)
        x, y = side, np.cross(e, side)
        w.part = "paint"                                          # and the tin, which goes its own way
        c = p + e * 126 + y * 52
        for j in range(7):
            a = math.tau * j / 7
            d = x * math.cos(a) + y * math.sin(a)
            w.plate(c + d * 14, d, e, (12, 6, 27), W.BLUE)
        for j in range(11):
            g = j / 10
            w.plate(c + y * (24 + 62 * g) + x * 26 * math.sin(3 * g + k) + e * (20 - 92 * g * g + 28 * g), e, y - e * 1.6 * g, (15 - 8 * g, 9, 21), (C, A, B)[k // 4])


def walls(w):
    """Two walls and a floor, six ways round: only the edges of the bricks where the ends have run along them."""
    w.part = "wall"
    for a in AXES:
        for z in (-1, 1):
            x, y = W.tangent_pair(a)
            x, y = [v for v in AXES if abs(v @ a) < 0.5]
            for i in range(15):
                r = 506 + 37 * i
                for v, u in ((x, y), (y, x)):
                    for s in (-1, 1):
                        w.plate(a * z * r + v * s * (43 + 2 * (i % 2)), v, a, (62, 9, 34), W.BLUE if i % 3 else (A, B, C)[i // 3 % 3])
            for i, (s, v) in enumerate(((1, x), (-1, x), (1, y), (-1, y))):
                w.sow(a * z * (560 + 90 * i) + v * s * 52, v * s, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if (int(q * 16 / math.pi) + int((lat + 1.6) * 7)) % 4 else (B, 0))


def build(w):
    man(w)
    arcs(w)
    ladders(w)
    walls(w)
    core(w)
    air.fill(w, "ladder", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "paint", "arc", "ladder0", "ladder1", "ladder2", "wall", "core")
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
    "whole": look(np.array([640.0, 700.0, 640.0]), Y * 0, 106, Y),
    "curve": look(np.array([330.0, 1010.0, 330.0]), np.array([420.0, 300.0, 0.0]), 104, Z),
    "under": look(np.array([420.0, 420.0, 90.0]), np.array([60.0, 900.0, 0.0]), 108, X),
    "man": look(np.array([560.0, 620.0, 380.0]), np.array([420.0, 400.0, 0.0]), 100, Y),
    "side": look(np.array([1040.0, 160.0, 260.0]), np.array([380.0, 440.0, 0.0]), 104, Y),
    "top": look(np.array([150.0, 900.0, -420.0]), np.array([0.0, 420.0, 260.0]), 106, Y),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Heiscomingdown", "cytoplasm": ("Fixings", "even"), "sky": "Hush"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Teasel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Archaeopteryx", "Mass", 4), ("Drongo", "Space", 4), ("Spoonwing", "Charge", 4), ("Macroglossum", "Time", 4), ("Rhamphorhynchus", "Time", 4))]
HIVES = []
