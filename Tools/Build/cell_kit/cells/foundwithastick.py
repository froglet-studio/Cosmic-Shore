"""A road cut down through very deep snow, with walls in layers on both sides and a bus along the bottom.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "foundwithastick"
SEED = 3770
NAME = "They Found the Road With a Stick"
DESCRIPTION = "There is a road under there somewhere. Every April they walk about on the top with a long stick, pushing it down, until it hits something that is not snow, and then they put a flag in and dig. It takes them till June. When they have finished there is a corridor with no roof on it, and the walls are as high as five buses, and if you look closely they are in layers, like a cake. Every layer is one night when it snowed. That thick one was in January, and the thin dirty one is a day when the wind blew from the desert. The bus comes along the bottom with everybody's nose on the glass. They are allowed to get out and touch it. Somebody always writes their name, and by August it has gone down the drain."
ORIGIN = {
    "maker": "a whole winter, put down one night at a time",
    "today": "a road, found again with a stick",
    "needs": "a bus with its lights on",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.96, -0.14, -0.24])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


FLOOR, HALF = -250.0, 74.0


def middle(q):
    return 742 + 34 * math.sin(3 * q + 0.4) + 14 * math.sin(7 * q)


def top(q, z):
    """How high the snow is, on the inside and on the outside of the road."""
    return 150 + 46 * math.sin(2 * q + 0.7 * z) + 22 * math.sin(5 * q - z)


def edge(q, z, y=0.0):
    """The face of the wall. It leans back a very little."""
    r = middle(q) + z * (HALF + 0.07 * (y - FLOOR) + 5 * math.sin(11 * q + 0.02 * y))
    return frame(q)[0] * r + Y * y


STORMS = (W.BLUE, A, W.BLUE, B, W.BLUE, W.BLUE, C, W.BLUE, A, W.BLUE, B, W.BLUE)


def walls(w):
    n = 104
    m = len(STORMS)
    for z in (-1, 1):
        for h in range(m):
            for i in range(n):
                q = math.tau * (i + 0.5 * (h % 2)) / n
                H = (top(q, z) - FLOOR) / m
                dip = 5 * math.sin(6 * q + h)
                y = FLOOR + H * (h + 0.5) + dip
                p = edge(q, z, y)
                t = W.unit(edge(q + 0.01, z, y) - edge(q - 0.01, z, y))
                L = np.linalg.norm(edge(q + math.pi / n, z, y) - edge(q - math.pi / n, z, y))
                w.part = "storm"
                w.plate(p, W.unit(np.cross(t, Y)), t, (H * 0.92, 15 + 4 * (h % 3), L * 0.95), STORMS[h])
                if h == 0 and i % 7 == 2:
                    w.sow(p - W.unit(p - Y * (p @ Y)) * z * 16 + Y * -8, Y, (W.BED, W.CLIMB, W.LEDGE)[i // 7 % 3])


def field(q, z, k):
    """The top of the snow, going away from the road in drifts."""
    r = middle(q) + z * (HALF + 30 + k * (225 if z > 0 else 215))
    drift = 30 * math.sin(4 * q + 5 * k * z) * k + 12 * math.sin(13 * q + 8 * k)
    fall = -60 * k * k if z > 0 else 36 * math.sin(math.pi * k)
    return frame(q)[0] * r + Y * (top(q, z) + 14 + drift + fall)


def snow(w):
    w.part = "snow"
    for z in (-1, 1):
        m = 5
        for h in range(m):
            k = (h + 0.5) / m
            p = field(0.3, z, k)
            n = round(math.tau * np.linalg.norm(p) / 62)
            for i in range(n):
                q = math.tau * (i + 0.5 * (h % 2)) / n
                x = field(q + 0.01, z, k) - field(q - 0.01, z, k)
                y = field(q, z, k + 0.02) - field(q, z, k - 0.02)
                u = W.unit(np.cross(x, y))
                u = u if u @ Y > 0 else -u
                L = np.linalg.norm(field(q + math.pi / n, z, k) - field(q - math.pi / n, z, k))
                w.plate(field(q, z, k), u, W.unit(x), (44, 13, L * 0.95), A if math.sin(4 * q + 5 * k * z) > 0.86 else W.BLUE)


def road(w):
    n = 92
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        o, t = frame(q)
        L = math.tau * middle(q) / n
        w.part = "road"
        for z in (-1, 1):
            w.plate(o * (middle(q) + z * 34) + Y * (FLOOR - 10), Y, t, (62, 10, L * 0.98), W.BLUE)
        if i % 2:
            w.plate(o * middle(q) + Y * (FLOOR - 3), Y, t, (7, 10, L * 0.7), C)


def bus(w, q, hue):
    o, t = frame(q)
    c = o * (middle(q) - 28) + Y * (FLOOR - 5)
    f = W.unit(edge(q + 0.02, 0) - edge(q - 0.02, 0))
    s = np.cross(Y, f)
    w.part = "bus"
    for z in (-1, 1):
        w.plate(c + s * z * 25 + Y * 24, s, f, (28, 6, 150), hue)
        w.plate(c + s * z * 25 + Y * 74, s, f, (12, 6, 150), hue)
        for i in range(5):
            w.plate(c + s * z * 24 + f * (-60 + 30 * i) + Y * 53, s, f, (27, 5, 25), W.BLUE)
        w.plate(c + f * z * 76 + Y * 24, f, s, (30, 6, 46), hue)
        w.plate(c + f * z * 76 + Y * 57, f, s, (32, 6, 46), W.BLUE)
        for i in (-1, 1):
            w.plate(c + s * z * 22 + f * i * 48 + Y * 6, s, f, (17, 7, 24), B if hue != B else A)
            w.plate(c + f * 80 + s * z * 16 + Y * 15, f, s, (9, 5, 11), C if hue != C else A)
    w.plate(c + Y * 84, Y, f, (48, 7, 150), hue)


def digger(w, q):
    """The one that throws it all up into the air and over the side."""
    o, t = frame(q)
    c = o * middle(q) + Y * (FLOOR - 5)
    s = np.cross(Y, t)
    w.part = "digger"
    for z in (-1, 1):
        w.plate(c + s * z * 32 + Y * 44, s, t, (48, 8, 92), C)
        for i in (-1, 0, 1):
            w.plate(c + s * z * 38 + t * i * 32 + Y * 14, s, t, (28, 10, 26), B)
        w.plate(c + s * z * 54 + t * 62 + Y * 36, s, t, (66, 8, 40), C)
    w.plate(c + Y * 71, Y, t, (62, 8, 92), C)
    w.plate(c + Y * 92 - t * 18, Y, t, (46, 34, 38), W.BLUE)
    for j in range(9):                                            # the screw at the front
        a = 1.25 * j
        e = Y * math.sin(a) + t * math.cos(a)
        w.plate(c + s * (12 * j - 48) + t * 68 + Y * 34 + e * 16, W.unit(np.cross(s, e) + s * 0.4), e, (11, 5, 30), B)
    w.part = "plume"
    for j in range(17):                                           # and up it goes
        g = j / 16
        for z in (-1, 1):
            p = c + t * (30 - 20 * g) + Y * (100 + 700 * g - 410 * g * g) + o * (10 + 300 * g) + t * z * (6 + 44 * g)
            w.plate(p, W.unit(Y + o * math.sin(2.1 * j + z)), W.unit(t + o * 0.5 * math.sin(j)), (16 + 22 * g, 11, 18 + 24 * g), A if j % 3 == 0 else W.BLUE)


def flags(w):
    """The sticks, and the ones who are still pushing them in, just in case."""
    for i in range(20):
        q = math.tau * (i + 0.3) / 20
        z = 1 if i % 2 else -1
        p = field(q, z, 0.12) + Y * 6
        o, t = frame(q)
        w.part = "flag"
        for h in range(2):
            w.plate(p + Y * (28 + 56 * h), o, Y, (8, 8, 54), C if h else B)
        w.plate(p + Y * 98 + t * 21, W.unit(o + t * 0.3), t, (28, 5, 40), C)
    w.part = "people"
    for k, (q, z, d) in enumerate(((0.52, 1, 0.45), (2.7, -1, 0.4), (4.4, 1, 0.5))):
        p = field(q, z, d) + Y * 7
        o, t = frame(q)
        person(w, p, Y, t, (B, A, C)[k], (C, B, A)[k], (1.5, 1.7), 0.9)
        w.plate(p + t * 34 + Y * 66, o, Y, (8, 8, 150), C)
    for k, (q, z, arms) in enumerate(((0.72, 1, (1.5, 1.6)), (0.80, 1, (0.3, 0.3)), (0.87, 1, (2.9, 0.3)), (3.3, -1, (1.6, 1.6)), (3.42, -1, (0.3, 2.6)), (5.2, 1, (1.5, 0.3)))):
        o, t = frame(q)
        person(w, o * (middle(q) + z * (HALF - 27)) + Y * (FLOOR - 5), Y, o * z, (A, C, B)[k % 3], (B, A, C)[k % 3], arms, 0.7)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + 0.8 * math.sin(3 * q)) < 0.45 else (C, 0))


def build(w):
    flags(w)
    bus(w, 0.55, C)
    bus(w, 3.05, B)
    bus(w, 4.9, C)
    digger(w, 1.75)
    road(w)
    walls(w)
    snow(w)
    core(w)
    land.first(w, "people", "flag", "bus", "digger", "plume", "road", "storm", "snow", "core")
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
    "whole": look(eye(0.9, 700, 900), Y * -90, 112, X),
    "corridor": look(eye(0.15, 756, -150), eye(0.62, 742, -170), 104, Y),
    "touch": look(eye(1.02, 736, -120), eye(0.72, 790, -200), 100, Y),
    "digger": look(eye(2.12, 742, 90), eye(1.75, 780, 40), 106, Y),
    "top": look(eye(2.45, 1000, 400), eye(2.95, 760, 60), 104, Y),
    "bus": look(eye(3.55, 760, -110), eye(3.05, 720, -200), 96, Y),
}
PARTS = {"nucleus": "Books", "membrane": "Weatherworks", "cytoplasm": ("Downhill", "layers"), "sky": "Wolves"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mammuthus", "Time", 2), ("Earwig", "Space", 4), ("Tapirus", "Charge", 2), ("MuskOx", "Mass", 2), ("Harvestman", "Time", 4))]
HIVES = []
