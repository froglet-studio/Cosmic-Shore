"""A hot spring as wide as a field, in rings of colour, with fingers of orange running away over the edge.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itsowntemperature"
SEED = 3710
NAME = "Each One Has Its Own Temperature"
DESCRIPTION = "Do not put your foot in it. In the middle it is blue, the bluest thing you have ever seen, and it goes down and down, and it is so hot that nothing can live in it at all. A little way out there is a ring where it is only very nearly too hot, and there is something that likes that. It lives there and nowhere else. Outside it is the next ring, and something else likes that better. They are all much too small to see, but there are so many of them, all standing exactly where it is comfortable, that they have painted the whole field. So it is a map of how hot it is, drawn by the people who live there. Keep to the boards. Somebody's hat is out in the yellow part, and it is going to stay there."
ORIGIN = {
    "maker": "hot water, coming up in the middle of a field",
    "today": "a ring for everybody, just where it is comfortable",
    "needs": "a gust of wind, and a hat",
}
G0 = 456.0
H = W.frame([0.18, 0.95, 0.24], [0.96, -0.12, -0.24])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def edge(q):
    """How the shape goes in and out, for the rings and for the fingers."""
    return 0.055 * math.sin(3 * q + 0.8) + 0.045 * math.sin(5 * q + 2) + 0.03 * math.sin(11 * q)


def ground(q, v):
    """v: 0 in the middle, 1 at the rim, and past that it runs away over the edge and down."""
    r = 474 + 470 * v
    y = 40 - 60 * v ** 2 + 11 * math.sin(6 * q + 3 * v)
    if v > 1:
        k = v - 1
        r = 944 + 150 * math.sin(min(1.45, k * 1.7))
        y = -20 - 470 * k ** 1.35 + 11 * math.sin(6 * q + 3 * v)
    return frame(q)[0] * r + Y * y


RINGS = ((0.16, W.BLUE), (0.33, A), (0.50, W.BLUE), (0.66, B), (0.80, W.BLUE), (1.02, C))
FINGERS = 23


def pool(w):
    m = 21
    top = 1.62
    for h in range(m):
        v = top * (h + 0.5) / m
        p = ground(0.3, v)
        n = round(math.tau * np.linalg.norm(p - Y * (p @ Y)) / 58)
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            a = ground(q + 0.01, v) - ground(q - 0.01, v)
            b = ground(q, v + 0.01) - ground(q, v - 0.01)
            u = W.unit(np.cross(a, b))
            u = u if u @ Y > 0 or v > 1.3 and u @ frame(q)[0] > 0 else -u
            H = np.linalg.norm(ground(q, v + top / m / 2) - ground(q, v - top / m / 2))
            L = np.linalg.norm(ground(q + math.pi / n, v) - ground(q - math.pi / n, v))
            vv = v + edge(q)
            hue = next((c for e, c in RINGS if vv < e), None)
            w.part = "ring"
            if hue is None:                                       # out here it runs in fingers, and they get thinner
                w.part = "finger"
                g = (q * FINGERS / math.tau + 0.35 * math.sin(4 * q) + 0.12 * math.sin(9 * v)) % 1.0
                wide = 0.62 - 0.42 * (vv - 1.02) / 0.6
                if g > wide:
                    if (h + i) % 2 and v < 1.4:
                        w.part = "crust"
                        w.plate(ground(q, v) - u * 9, u, W.unit(a), (H * 0.8, 9, L * 0.8), W.BLUE)
                    continue
                hue = C if g < wide * 0.66 else B
            step = 5 * sum(vv > e for e, _ in RINGS)              # each of them stands a little higher than the last, on its own lip
            w.plate(ground(q, v) + u * step, u, W.unit(a), (H * 0.95, 13, L * 0.95), hue)
            if h == 12 and i % 5 == 1:
                w.sow(ground(q, v) + u * (step + 8), u, (W.BED, W.CLIMB, W.LEDGE)[i // 5 % 3])


def boards(w):
    """The way across, on legs, and it goes nowhere near the middle."""
    n = 96
    P = [ground(q, 0.74 + 0.13 * math.sin(3 * q + 2.2)) + Y * 62 for q in np.linspace(0, math.tau, n, endpoint=False)]
    for i in range(n):
        p, t = P[i], P[(i + 1) % n] - P[i - 1]
        f = W.unit(t)
        s = np.cross(Y, f)
        L = np.linalg.norm(P[(i + 1) % n] - p)
        w.part = "board"
        w.plate(p, Y, f, (54, 8, L * 0.96), A if i % 2 else W.BLUE)
        w.part = "rail"
        for z in (-1, 1):
            w.plate(p + s * z * 30 + Y * 34, s, f, (8, 6, L * 0.98), A)
            if i % 2 == 0:
                w.plate(p + s * z * 30 + Y * 16, s, Y, (6, 6, 30), A)
                w.plate(p + s * z * 20 - Y * 28, s, Y, (8, 8, 46), A)
    return P


def folk(w):
    n = 96
    for k, (i, look_, arms) in enumerate(((4, 1, (1.5, 1.2)), (7, 1, (0.3, 0.3)), (9, 1, (2.9, 0.4)), (33, -1, (0.4, 0.4)), (52, 1, (0.3, 1.4)), (54, 1, (0.3, 0.3)), (78, -1, (1.4, 1.4)))):
        q = math.tau * i / n
        w.part = "people"
        p = ground(q, 0.74 + 0.13 * math.sin(3 * q + 2.2)) + Y * 67
        person(w, p, Y, -frame(q)[0] * look_, (B, C, B)[k % 3], (C, B, W.BLUE)[k % 3], arms, 0.72)
    w.part = "hat"                                                # and there it is
    p = ground(0.60, 0.44) + Y * 40
    u = W.unit(Y + X * 0.2)
    for j in range(8):
        a = math.tau * j / 8
        e = X * math.cos(a) + Z * math.sin(a)
        w.plate(p + e * 31, u, np.cross(Y, e), (23, 6, 25), C)
        w.plate(p + e * 15 + u * 16, e, u, (12, 6, 26), C)
    w.plate(p + u * 31, u, X, (25, 6, 25), C)


def steam(w):
    """It goes up off the middle, and leans the way that the hat went."""
    w.part = "steam"
    for k in range(9):
        q0 = math.tau * k / 9 + 0.3 * math.sin(4 * k)
        for j in range(8):
            g = j / 7
            q = q0 + 0.55 * g * g + 0.10 * math.sin(3 * g + k)
            o, t = frame(q)
            c = o * (520 + 46 * math.sin(2.2 * k) + 90 * g + 16 * math.sin(5 * g + k)) + Y * (110 + (430 + 90 * math.sin(k)) * g)
            r = 24 + 30 * math.sin(math.pi * min(1, 0.25 + 0.8 * g))
            for i in range(5):
                a = math.tau * i / 5 + g
                e = o * math.cos(a) + t * math.sin(a)
                w.plate(c + e * r, W.unit(e + Y * 0.3), np.cross(Y, e), (38, 8, r * 1.2), W.BLUE)


def beasts(w):
    """They come for the warm, and stand with their backs to it."""
    for k in range(6):
        q = 3.5 + 0.17 * k + 0.05 * math.sin(3 * k)
        o, t = frame(q)
        c = ground(q, 0.97) + Y * 24
        f = W.unit(o + t * (0.8 if k % 2 else -0.5))
        s = np.cross(Y, f)
        w.part = "beast"
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + f * a * 24 + s * b * 10 + Y * 17, s, Y, (9, 9, 34), B)
        w.plate(c - f * 13 + Y * 51, Y, f, (31, 32, 42), B)
        w.plate(c + f * 20 + Y * 60, Y, f, (36, 48, 24), B)
        w.plate(c + f * 45 + Y * 50, W.unit(f - Y * 0.4), s, (30, 22, 24), A)
        for b in (-1, 1):
            w.plate(c + f * 43 + s * b * 19 + Y * 71, s, W.unit(Y + s * b * 0.4), (6, 6, 17), C)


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
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(lat - 0.09 - 0.05 * math.sin(4 * q)) < 0.10 else (W.BLUE, 0))


def build(w):
    folk(w)
    beasts(w)
    boards(w)
    pool(w)
    steam(w)
    core(w)
    air.fill(w, "drop", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="leaf")
    land.first(w, "people", "hat", "beast", "rail", "board", "ring", "finger", "crust", "steam", "core")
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
    "whole": look(eye(0.9, 480, 980), Y * -40, 110, X),
    "rings": look(eye(0.3, 1000, 420), eye(0.5, 500, 0), 106, Y),
    "boards": look(eye(0.15, 860, 170), eye(0.62, 830, 90), 104, Y),
    "hat": look(eye(0.42, 760, 210), eye(0.60, 680, 60), 92, Y),
    "beasts": look(eye(3.35, 1040, 190), eye(3.9, 930, 30), 104, Y),
    "edge": look(eye(2.2, 1080, 120), eye(2.6, 1010, -180), 108, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Swamphouse", "cytoplasm": ("Spore", "layers"), "sky": "Geysers"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "DesertRose", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Deathstalker", "Charge", 4), ("Ceratotherium", "Mass", 2), ("Watusi", "Space", 2), ("Monitor", "Time", 4), ("Phrynosoma", "Time", 4))]
HIVES = []
