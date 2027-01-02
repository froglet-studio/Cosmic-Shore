"""A mud town in the desert, with tall towers that catch the wind and send it downstairs.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "coolerinthebasement"
SEED = 3530
NAME = "It Is Cooler in the Basement"
DESCRIPTION = "It is forty-five degrees out there. But if you put up a tall tower with slots in it, on top of your house, it will catch whatever wind there is, from any side, and send it down inside, and it goes over some water in the cellar and comes out cold. Nobody has to turn a handle. The people who built the town have been dead for a thousand years, and it still works, and in the hot part of the day the whole family is in the basement with a melon. At night they go up and sleep on the roof. The wind that is orange is still hot. Go in at the top of a tower with it, and come out at the bottom where it is blue."
ORIGIN = {
    "maker": "no rain, and a wind with nothing to do",
    "today": "a tall tower on every house, and water in the cellar",
    "needs": "some more wind",
}
G0 = 456.0
H = W.frame([0.28, 0.91, 0.30], [0.93, -0.20, -0.30])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


GROUND = 470.0                    # the ball is the water under the town, and the town stands a little above it


def hood(d):
    x, y = W.tangent_pair(d)
    return x, y


def tower(w, c, u, f, tall, wide, hot):
    """Four corners, and between them slots at the top, on every side, and open from top to bottom inside."""
    s = np.cross(u, f)
    w.part = "tower"
    m = max(3, round(tall / 62))
    for i in range(m):
        h = tall * (i + 0.5) / m
        g = 1 - 0.16 * h / tall
        for x, z in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            w.plate(c + (f * x + s * z) * wide * g + u * h, W.unit(f * x + s * z), u, (24, 15, tall / m * 0.96), B)
    for x, z in ((f, s), (-f, s), (s, f), (-s, f)):               # the slots
        for j in range(-1, 2):
            w.part = "slot"
            w.plate(c + x * wide * 0.86 + z * j * wide * 0.40 + u * (tall * 0.80), z, u, (12, 8, tall * 0.30), W.BLUE)
        w.part = "tower"
        w.plate(c + x * wide * 0.92 + u * (tall * 0.60), x, z, (16, 11, wide * 1.36), B)
        w.plate(c + x * wide * 0.88 + u * (tall * 0.985), x, z, (18, 13, wide * 1.50), B)
        w.plate(c + x * wide * 1.02 + u * (tall * 0.26), x, z, (tall * 0.40, 8, wide * 1.25), W.BLUE)
    w.plate(c + u * (tall + 12), u, f, (wide * 1.72, 10, wide * 1.72), W.BLUE)


def dome(w, c, u, f, r, hue):
    s = np.cross(u, f)
    w.part = "dome"
    for h in range(4):
        lat = math.pi / 2 * (h + 0.5) / 4.4
        n = max(5, round(math.tau * r * math.cos(lat) / 34))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e = (f * math.cos(a) + s * math.sin(a)) * math.cos(lat) + u * math.sin(lat) * 1.15
            w.plate(c + e * r, W.unit(e), s * math.cos(a) - f * math.sin(a), (math.pi / 2 * r / 4.4 * 0.9, 9, math.tau * r * math.cos(lat) / n * 0.92), hue)


def house(w, c, u, f, a, b, tall, door):
    """Four walls and a flat roof with an edge to it."""
    s = np.cross(u, f)
    w.part = "house"
    for x, z, p, q in ((f, s, a, b), (-f, s, a, b), (s, f, b, a), (-s, f, b, a)):
        n = max(2, round(2 * q / 62))
        for i in range(n):
            y = q * (2 * (i + 0.5) / n - 1)
            if x is f and door and abs(y) < q / n:
                continue
            w.plate(c + x * p + z * y + u * tall / 2, x, z, (tall * 0.96, 10, 2 * q / n * 0.95), W.BLUE if i % 2 else B)
        w.plate(c + x * p + u * (tall + 10), x, z, (15, 11, 2 * q), B)
    n = max(2, round(2 * b / 52))
    for i in range(n):
        w.plate(c + s * b * (2 * (i + 0.5) / n - 1) + u * (tall - 4), u, f, (2 * b / n * 0.93, 7, 2 * a * 0.9), W.BLUE)


def draught(w, c, u, f, tall, wide):
    """Hot when it comes over the desert, and cold when it comes out."""
    s = np.cross(u, f)
    w.part = "hot"
    for z in (-1, 0, 1):
        P = []
        for i in range(17):
            g = i / 16
            P.append(c - f * (290 * (1 - g) + 14) + s * z * (24 + 40 * (1 - g)) + u * (tall * 0.82 + 30 * math.sin(4.2 * g + z) * (1 - g)))
        for a, b in zip(P, P[1:]):
            w.plate((a + b) / 2, u, b - a, (17, 8, np.linalg.norm(b - a) * 0.95), C)
    w.part = "cold"
    n = max(4, round(tall * 0.72 / 42))
    for i in range(n):                                            # winding down the inside of the tower
        for k in range(3):
            a = math.tau * k / 3 + 0.55 * i
            e = f * math.cos(a) + s * math.sin(a)
            w.plate(c + e * wide * 0.40 + u * (tall * 0.76 - tall * 0.70 * (i + 0.5) / n), e, W.unit(np.cross(u, e) * 0.5 - u), (17, 8, tall * 0.70 / n * 1.0), A if i > n * 0.35 else C)
    for z in (-1, 0, 1):
        for i in range(6):
            g = i / 5
            p = c + f * (wide + 16 + 42 * i) + s * z * (16 + 15 * i) + u * (17 + 8 * math.sin(3 * g + z))
            w.plate(p, u, f + s * z * 0.35, (18, 8, 40), A)


# where the big houses are: round, up or down, which way the wind comes, how tall
BIG = ((0.0, 0.18, 0.4, 420), (1.15, -0.32, 1.3, 350), (2.1, 0.42, 2.6, 385), (3.2, -0.12, 3.4, 440), (4.25, 0.40, 4.0, 360), (5.2, -0.36, 5.3, 400))


def big(i):
    q, lat, turn, tall = BIG[i]
    u = W.unit(at(q, 1, lat))
    x, y = hood(u)
    f = x * math.cos(turn) + y * math.sin(turn)
    return u * GROUND, u, f, np.cross(u, f), tall


def town(w):
    taken = []
    for i in range(6):
        c, u, f, s, tall = big(i)
        tower(w, c, u, f, tall, 52, True)
        draught(w, c, u, f, tall, 52)
        for z in (-1, 1):
            house(w, c + s * z * 128 - f * 8, u, s * z, 64, 86, 86 + 14 * (i % 3), True)
            dome(w, c + s * z * 128 - f * 8 + u * (90 + 14 * (i % 3)), u, f, 44, A if z > 0 else C)
        taken.append((u, 0.80))
        for z in (-1, 1):
            w.sow(c + s * z * 214 + u * 4, u, (W.BED, W.CLIMB, W.LEDGE)[(i + (z > 0)) % 3])
        w.sow(c - f * 150 + u * 4, u, W.BED)
    for i, d in enumerate(W.fibonacci(96)):                       # and the small ones between
        d = np.asarray(d, float)
        if any(d @ u > math.cos(0.54) for u, _ in taken):
            continue
        x, y = hood(d)
        a = 0.7 * i
        f = x * math.cos(a) + y * math.sin(a)
        tall = 52 + 20 * (i % 3)
        house(w, d * GROUND, d, f, 40, 44, tall, True)
        if i % 3 == 0:
            tower(w, d * (GROUND + tall), d, f, 130 + 26 * (i % 4), 23, False)
        elif i % 3 == 1:
            dome(w, d * (GROUND + tall), d, f, 32, C if i % 2 else A)


def desert(w):
    """Hills of sand all round, a long way off, with the wind going over them."""
    w.part = "sand"
    n = 88
    for h in range(4):
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            r = 985 + 34 * h
            y = -420 + 62 * h + 40 * math.sin(5 * q + 0.8 * h) + 20 * math.sin(11 * q - h)
            o, t = frame(q)
            w.plate(o * r + Y * y, W.unit(Y - o * 0.8), t, (62, 10, math.tau * r / n * 0.96), C if h == 3 else W.BLUE if h % 2 else C)


def folk(w):
    w.part = "people"
    for i in range(6):
        c, u, f, s, tall = big(i)
        roof = 86 + 14 * (i % 3)
        if i % 2:                                                 # asleep on the roof
            p = c + s * (128 + 40) + f * 58 + u * (roof + 8)
            person(w, p - f * 40, f, u, (B, A)[i // 2 % 2], (A, C)[i // 2 % 2], (0.3, 0.3), 0.62)
        else:
            person(w, c + f * 210 + s * 34 + u * 2, u, -f, (A, C, A)[i // 2], (C, A, B)[i // 2], ((1.4, 1.4), (0.3, 0.3), (2.8, 0.3))[i // 2], 0.85)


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
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(9 * lat + 0.7 * math.sin(4 * q)) > 0.35 else (W.BLUE, 0))


def build(w):
    folk(w)
    town(w)
    desert(w)
    core(w)
    land.first(w, "people", "cold", "hot", "slot", "tower", "dome", "house", "sand", "core")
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
    "whole": look(eye(0.5, 1050, 560), Y * -40, 106, Y),
    "tower": look(big(0)[0] + big(0)[1] * 330 - big(0)[2] * 420 + big(0)[3] * 130, big(0)[0] + big(0)[1] * 270, 100, big(0)[1]),
    "inside": look(big(3)[0] + big(3)[1] * 375, big(3)[0] + big(3)[1] * 30 + big(3)[2] * 8, 108, big(3)[2]),
    "street": look(big(3)[0] + big(3)[1] * 120 + big(3)[2] * 390, big(3)[0] + big(3)[1] * 150, 104, big(3)[1]),
    "roofs": look(big(2)[0] + big(2)[1] * 300 + big(2)[3] * 330, big(2)[0] + big(2)[1] * 120, 104, big(2)[1]),
    "desert": look(eye(3.6, 820, -160), eye(4.5, 960, -300), 104, Y),
}
PARTS = {"nucleus": "Auger", "membrane": "Twisters", "cytoplasm": ("Mirage", "streams"), "sky": "Threeriddles"}
FLORA = [
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Warthog", "Charge", 4), ("DesertLocust", "Time", 4), ("Armadillo", "Mass", 4), ("Oryx", "Space", 2), ("Chlamyphorus", "Charge", 4))]
HIVES = []
