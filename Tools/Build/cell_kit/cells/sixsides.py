"""A wind that goes round the top of a planet with six straight sides.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sixsides"
SEED = 3500
NAME = "Six Sides, and Nobody Drew Them"
DESCRIPTION = "At the top of Saturn there is a storm with six sides. They are straight, and every one of them is wider than the Earth. When the pictures first came back, people looked at them for quite a long time and did not say anything. It is only a wind, a fast one with a slower one on each side of it, and if you spin a bucket of water in the right way it will do the same thing. Nobody drew it. In the middle there is a round hole with a wall of cloud, and it goes all of the way down. There is an Earth beside it, so that you can see. Go round with the wind and take the corners, and see if you can get it to go round in a circle. It will not."
ORIGIN = {
    "maker": "a planet with nobody on it",
    "today": "a fast wind between two slow ones",
    "needs": "one more time round, every ten hours and thirty-nine minutes",
}
G0 = 456.0
H = W.frame([0.18, 0.96, 0.22], [0.96, -0.10, -0.25])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def corner(q):
    """How far a six-sided thing reaches, against a round one."""
    c = (q + math.pi / 6) % (math.pi / 3) - math.pi / 6
    return math.cos(math.pi / 6) / math.cos(c) * 1.075


def deck(q, v):
    """The tops of the clouds. v goes from 0 at the hole to 1 outside, round, then six-sided, then round again."""
    six = math.sin(math.pi * min(1, v * 1.12)) ** 0.7 if 0 < v < 0.89 else 0.0
    r = (505 + 575 * v) * ((1 - six) + six * corner(q))
    y = -150 + 330 * v ** 1.2 + 34 * math.cos(19 * v)
    return frame(q)[0] * r + Y * y


JET = 0.60


def clouds(w):
    w.part = "cloud"
    m = 19
    for h in range(m):
        v = (h + 0.5) / m
        if abs(v - JET) < 0.06:
            continue
        n = round(math.tau * (505 + 575 * v) / 54)
        hue = (B, W.BLUE, C, W.BLUE, B, W.BLUE)[h % 6]
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            p = deck(q, v)
            along = deck(q + 0.01, v) - deck(q - 0.01, v)
            out = deck(q, v + 0.01) - deck(q, v - 0.01)
            w.plate(p, W.unit(np.cross(along, out)), along, (np.linalg.norm(out) / 0.02 / m * 0.84, 10, np.linalg.norm(along) / 0.02 * math.tau / n * 0.95), hue)
            if h % 5 == 2 and i % 15 == 4:
                w.sow(p + Y * 8, W.unit(np.cross(along, out)), (W.BED, W.CLIMB, W.LEDGE)[i // 15 % 3])


def jet(w):
    """The wind itself, in arrow heads."""
    w.part = "jet"
    n = 126
    for i in range(n):
        q = math.tau * i / n
        p = deck(q, JET) + Y * 20
        f = W.unit(deck(q + 0.02, JET) - deck(q - 0.02, JET))
        s = np.cross(Y, f)
        for z in (-1, 1):
            w.plate(p + s * z * 21 + Y * 12, W.unit(Y + s * z * 0.4), W.unit(f - s * z * 0.62), (27, 13, 50), C)
        if i % 3 == 0:
            w.plate(p + Y * 50, Y, f, (12, 11, 78), C)


def eye_wall(w):
    """The hole, with a wall of cloud that winds down it."""
    w.part = "eye"
    for k in range(5):
        for i in range(34):
            g = i / 34
            q = math.tau * k / 5 + 2.2 * g
            r = 500 + 26 * math.sin(math.pi * g)
            o, t = frame(q)
            w.plate(o * r + Y * (-165 - 350 * g), o, W.unit(t * r * 2.2 - Y * 350), (52, 12, 1.0 * math.hypot(r * 2.2, 350) / 34 * 0.95), (B, C, B, A, C)[k])


def whirls(w):
    """A round storm beside each of the six sides."""
    w.part = "whirl"
    for k in range(6):
        q = math.tau * k / 6 + (0.09 if k % 2 else -0.06)
        c = deck(q, 0.87) + Y * 62
        o, t = frame(q)
        for arm in range(3):
            for i in range(13):
                g = (i + 0.5) / 13
                a = math.tau * arm / 3 + 3.6 * g
                r = 14 + 100 * g
                e = o * math.cos(a) + t * math.sin(a)
                d = W.unit((t * math.cos(a) - o * math.sin(a)) * r * 3.6 + e * 100)
                w.plate(c + e * r + Y * 26 * g, W.unit(Y - e * 0.3), d, (14 + 16 * g, 10, math.hypot(r * 3.6, 100) / 13 * 0.96), B if k % 2 else C)


def small(w):
    """An Earth, for the size of it, and what took the pictures."""
    o, t = frame(0.55)
    c = deck(0.55, JET) + Y * 262
    R = 86
    w.part = "earth"
    for h in range(8):
        lat = math.pi * ((h + 0.5) / 8 - 0.5)
        n = max(5, round(18 * math.cos(lat)))
        for i in range(n):
            a = math.tau * i / n
            e = o * math.cos(a) + t * math.sin(a)
            d = e * math.cos(lat) + Y * math.sin(lat)
            w.plate(c + d * R, d, t * math.cos(a) - o * math.sin(a), (math.pi * R / 8 * 0.9, 9, math.tau * R * math.cos(lat) / n * 0.92), W.BLUE if h in (0, 7) else C if math.sin(2 * a + 1.7 * lat) + 0.4 * math.sin(3 * a) > 0.45 else A)
    o, t = frame(3.7)
    c = o * 700 + Y * 430
    f = W.unit(-c)
    s = np.cross(Y, f)
    s = W.unit(s)
    u = np.cross(f, s)
    w.part = "craft"
    for j in range(10):                                           # its dish
        a = math.tau * j / 10
        e = s * math.cos(a) + u * math.sin(a)
        w.plate(c - f * 34 + e * 36, W.unit(e * 0.5 - f), s * math.cos(a + math.pi / 2) + u * math.sin(a + math.pi / 2), (38, 6, 24), W.BLUE if j % 2 else C)
    for h in range(3):
        w.plate(c + f * (6 + 32 * h), s, f, (30 - 4 * h, 30 - 4 * h, 30), C if h % 2 else B)
    for g in range(4):
        w.plate(c + s * (34 + 38 * g) + f * 10, u, s, (9, 9, 36), W.BLUE)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 1.6) * 9) % 3 else (A, 0))


def build(w):
    small(w)
    whirls(w)
    jet(w)
    clouds(w)
    eye_wall(w)
    core(w)
    air.fill(w, "cloud", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "earth", "craft", "whirl", "jet", "cloud", "eye", "core")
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
    "whole": look(eye(0.3, 330, 1090), Y * -100, 112, frame(0.3)[0] * -1),
    "jet": look(deck(1.0, JET) + Y * 110, deck(1.45, JET) + Y * 50, 104, Y),
    "corner": look(deck(2.3, 0.5) + Y * 190, deck(2.62, JET), 106, Y),
    "earth": look(deck(0.05, 0.86) + Y * 260, deck(0.55, JET) + Y * 170, 104, Y),
    "hole": look(eye(4.0, 640, 260), eye(4.0 + math.pi * 0.75, 500, -330), 106, Y),
    "below": look(eye(5.0, 900, -480), Y * -40, 106, Y),
}
PARTS = {"nucleus": "Satellites", "membrane": "Weatherworks", "cytoplasm": ("Spaceflight", "streams"), "sky": "Giantrise"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Birch", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonwing", "Mass", 4), ("Owlfly", "Charge", 4), ("Tipula", "Time", 4), ("Microraptor", "Space", 4), ("Rhamphorhynchus", "Space", 4))]
HIVES = []
