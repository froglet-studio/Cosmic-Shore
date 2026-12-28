"""A village at the bottom of a valley, very quiet, under all the snow that has not come down yet.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donotslam"
SEED = 3690
NAME = "Do Not Slam the Door"
DESCRIPTION = "It has been snowing for nine days. It is all still up there. You can see it if you lean back, over the roofs, a great curl of it sticking out from the top of the mountain with nothing under it. So they have taken the clapper out of the church bell, and tied up the dogs' mouths with a scarf, and they are all wearing socks. They have been playing cards since Tuesday and nobody has said snap. There are fences on the slopes, and the fences are holding on. Last night somebody had to sneeze, and went down into the cellar to do it, with a pillow, and the whole village stood and looked up. A little bit came down. It was about as much as you would put on a cake. Fly very quietly."
ORIGIN = {
    "maker": "nine days of snow",
    "today": "a curl of it with nothing under it",
    "needs": "somebody with a cold",
}
G0 = 456.0
H = W.frame([0.26, 0.92, 0.28], [0.94, -0.18, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def slope(q, v):
    """The side of the valley. v goes from 0 at the foot to 1 at the top."""
    r = 560 + 355 * v ** 0.8 + 30 * math.sin(3 * q + 1) * v + 18 * math.sin(8 * q + 3 * v)
    y = -330 + 660 * v ** 1.25 + 70 * math.sin(2 * q + 0.4) * v + 34 * math.sin(5 * q) * v
    return frame(q)[0] * r + Y * y


def lie(q, v):
    a = slope(q + 0.01, v) - slope(q - 0.01, v)
    b = slope(q, min(1, v + 0.01)) - slope(q, max(0, v - 0.01))
    n = W.unit(np.cross(a, b))
    p = slope(q, v)
    if n @ (Y - W.unit(p - Y * (p @ Y))) < 0:
        n = -n
    return n, W.unit(a), W.unit(b)


def snow(w):
    """One great sheet of it, in courses, with a crack that was not there yesterday."""
    m = 15
    for h in range(m):
        v = (h + 0.5) / m
        r = np.linalg.norm(slope(0.3, v) - Y * (slope(0.3, v) @ Y))
        n = round(math.tau * r / 60)
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            crack = 0.60 + 0.05 * math.sin(4 * q) + 0.02 * math.sin(17 * q)
            if abs(v - crack) < 0.034 and math.sin(q + 0.8) > -0.35:
                continue
            u, a, b = lie(q, v)
            H = np.linalg.norm(slope(q, v + 0.5 / m) - slope(q, v - 0.5 / m))
            L = np.linalg.norm(slope(q + math.pi / n, v) - slope(q - math.pi / n, v))
            w.part = "snow" if h > 2 else "field"
            lift = 13 if v > crack else 0
            w.plate(slope(q, v) + u * lift, u, a, (H * 0.95, 14, L * 0.95), (A if h % 4 == 3 else W.BLUE) if h > 2 else W.BLUE)
            if h == 2 and i % 7 == 2:
                w.sow(slope(q, v) + u * 10, u, (W.BED, W.CLIMB, W.LEDGE)[i // 7 % 3])


def curl(w):
    """It sticks out from the top, over the village, with nothing under it."""
    w.part = "curl"
    n = 96
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        big = 0.72 + 0.28 * math.sin(3 * q + 0.7)
        o, t = frame(q)
        p = slope(q, 1.0)
        L = math.tau * np.linalg.norm(p - Y * (p @ Y)) / n
        P = [p]
        for g in range(1, 8):
            a = 1.05 + 0.50 * g                                   # up, over, and back under
            P.append(P[-1] + (o * math.cos(a) * 1.0 + Y * math.sin(a)) * 40 * big)
        for g, (x, y) in enumerate(zip(P, P[1:])):
            d = y - x
            r = np.linalg.norm((x + y) / 2 - Y * (((x + y) / 2) @ Y))
            w.plate((x + y) / 2, W.unit(np.cross(d, t)), t, (np.linalg.norm(d) * 0.96, 13, math.tau * r / n * 0.96), A if g % 3 == 1 else W.BLUE)


def fences(w):
    w.part = "fence"
    for h, v in enumerate((0.36, 0.50, 0.73, 0.86)):
        r = np.linalg.norm(slope(0.3, v) - Y * (slope(0.3, v) @ Y))
        n = round(math.tau * r / 54)
        for i in range(n):
            if (i + 5 * h) % 11 > 6:
                continue
            q = math.tau * (i + 0.5) / n
            u, a, b = lie(q, v)
            p = slope(q, v) + u * 12
            up = W.unit(u + b * 0.35)
            for g in range(3):
                w.plate(p + up * (17 + 19 * g), W.unit(np.cross(a, up)), a, (8, 7, 51), C)
            w.plate(p + up * 28, a, up, (10, 10, 58), B)


def rocks(w):
    """The tops, sticking out behind."""
    w.part = "rock"
    for k in range(13):
        q = math.tau * (k + 0.3 * math.sin(5 * k)) / 13
        o, t = frame(q)
        p = slope(q, 1.0) + o * 26 - Y * 40
        tall = 130 + 60 * math.sin(2.7 * k) ** 2
        for h in range(5):
            g = (h + 0.5) / 5
            for e in (o, -o, t, -t):
                c = p + e * 58 * (1 - g) + Y * tall * g
                if np.linalg.norm(c) > 1150:
                    continue
                w.plate(c, W.unit(e + Y * 0.4), np.cross(e, Y), (tall / 5 * 1.04, 11, max(13, 114 * (1 - g))), B if h < 4 else W.BLUE)


def house(w, c, u, f, size, hue):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + size * (s * z * 32 + u * 24), s, f, (46 * size, 9, 84 * size), hue)
        w.plate(c + size * (f * z * 42 + u * 24), f, s, (46 * size, 9, 58 * size), W.BLUE)
        w.plate(c + size * (f * z * 42 + u * 56), f, s, (22 * size, 9, 34 * size), hue)
        w.plate(c + size * (s * z * 24 + u * 62), W.unit(u + s * z * 0.72), f, (62 * size, 8, 112 * size), C if hue != C else B)
        w.part = "roof"                                           # and as much snow again on the roof
        w.plate(c + size * (s * z * 26 + u * 76), W.unit(u + s * z * 0.72), f, (58 * size, 16 * size, 106 * size), W.BLUE)
        w.part = "house"
    w.plate(c + size * (f * 20 + s * 13 + u * 96), f, u, (15 * size, 15 * size, 36 * size), hue)


def village(w):
    k = 0
    for i, d in enumerate(W.fibonacci(54)):
        d = np.asarray(d, float)
        if d @ Y < -0.55 or d @ CHURCH > 0.94:
            continue
        q = math.atan2(d @ Z, d @ X)
        f = frame(q + 0.4 * math.sin(3 * i))[1]
        f = W.unit(f - d * (f @ d))
        house(w, d * (G0 + 2), d, f, 0.78 + 0.16 * math.sin(2.2 * i), (C, B, C)[i % 3])
        k += 1
        if k % 4 == 0:
            w.part = "people"                                     # everybody is out, looking up, in socks
            s = np.cross(d, f)
            p = W.unit(d * G0 + s * 78) * (G0 + 2)
            person(w, p, W.unit(p), W.unit(p - Y * (p @ Y)), (A, B, C)[k // 4 % 3], (B, C, A)[k // 4 % 3], ((0.3, 0.3), (2.3, 2.3), (0.3, 2.3))[k // 4 % 3], 0.66)


CHURCH = W.unit(X * 0.42 + Y * 0.86 + Z * 0.30)


def church(w):
    u = CHURCH
    f = W.unit(np.cross(u, X))
    s = np.cross(u, f)
    c = u * (G0 + 2)
    house(w, c - f * 70, u, f, 1.35, B)
    w.part = "tower"
    for h in range(5):
        if h == 4:                                                # open at the top, where the bell is
            for x in (-1, 1):
                for z in (-1, 1):
                    w.plate(c + f * (30 + x * 23) + s * z * 23 + u * (22 + 44 * h), s, u, (9, 9, 44), B)
            continue
        for e, g in ((f, s), (-f, s), (s, f), (-s, f)):
            w.plate(c + f * 30 + e * 27 + u * (22 + 44 * h), e, g, (42, 8, 52), B if h % 2 == 0 else W.BLUE)
    for h in range(4):
        r = 40 - 10 * h
        for j in range(4):
            a = math.tau * (j + 0.5) / 4
            e = f * math.cos(a) + s * math.sin(a)
            w.plate(c + f * 30 + e * r * 0.7 + u * (238 + 34 * h), W.unit(e + u * 0.3), np.cross(u, e), (37, 7, max(9, r * 1.4)), C)
    w.part = "bell"
    for j in range(6):
        a = math.tau * j / 6
        e = f * math.cos(a) + s * math.sin(a)
        w.plate(c + f * 30 + e * 11 + u * 196, W.unit(e + u * 0.3), u, (13, 5, 25), C)
    w.part = "people"                                             # with the clapper in one hand
    person(w, c + f * 84, u, f, A, C, (1.5, 0.3), 0.8)
    w.plate(c + f * 116 - s * 14 + u * 58, s, u, (11, 11, 30), C)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(6 * lat + 1.2 * math.sin(2 * q)) < 0.6 else (C, 0))


def build(w):
    church(w)
    village(w)
    fences(w)
    curl(w)
    snow(w)
    rocks(w)
    core(w)
    air.fill(w, "broom", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "people", "bell", "tower", "house", "roof", "fence", "curl", "snow", "field", "rock", "core")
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
    "whole": look(eye(0.9, 420, 1000), Y * -60, 112, X),
    "village": look(eye(0.3, 760, 330), Y * 260, 104, Y),
    "up": look(eye(2.0, 540, -60), eye(2.15, 930, 420), 108, Y),
    "curl": look(eye(3.4, 800, 330), eye(4.0, 940, 430), 104, Y),
    "slope": look(eye(4.6, 700, 40), eye(5.3, 830, 130), 106, Y),
    "church": look(CHURCH * 760 + eye(0.0, 330, 0), CHURCH * 600, 100, Y),
}
PARTS = {"nucleus": "Castle", "membrane": "Icefishing", "cytoplasm": ("Advent", "even"), "sky": "Wolves"}
FLORA = [
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CobraLily", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Owl", "Space", 2), ("Ailurus", "Mass", 4), ("Tarsier", "Charge", 4), ("PeacockSpider", "Time", 4), ("ViolinBeetle", "Space", 4))]
HIVES = []
