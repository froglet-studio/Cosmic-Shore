"""A railway up a hill, with two cars on one rope, so that each pulls the other.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlyonerope"
SEED = 3580
NAME = "There Is Only the One Rope"
DESCRIPTION = "The hill is too steep for a train, so there are two cars and one rope, and the rope goes up to the top and round a wheel and down again, with a car on each end of it. When one of them is coming down it pulls the other one up. That is all there is to it. They meet in the middle, every time, exactly, at the only place where there are two tracks, and everybody in the one going up looks at everybody in the one going down. Nobody waves, and then one person does. Then they are gone. If they ever did not meet in the middle, then something would be wrong with the rope. There are three of these hills. Go up with one car and come down with the other."
ORIGIN = {
    "maker": "a hill, and some shopping",
    "today": "one rope, and a car on each end",
    "needs": "somebody at the top who wants to come down",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.28], [0.95, -0.16, -0.27])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


HILLS = 3
WHERE = (0.16, 0.36, 0.44)        # how far up the first car of each hill has got


def rail(k, g):
    """Up the hill. g is 0 at the bottom and 1 at the top."""
    o, t = frame(math.tau * k / HILLS + 0.3)
    p = o * (560 + 330 * g) + Y * (-520 + 920 * g)
    f = W.unit(o * 330 + Y * 920)
    n = W.unit(-o * 920 + Y * 330)                               # the side that looks in at the core
    return p + n * 26 * math.sin(math.pi * g), f, n, t


LONG = math.hypot(330, 920)


def apart(g):
    """How far each track is from the middle. They only part for the place where the cars meet."""
    d = abs(g - 0.5)
    return 0.0 if d > 0.15 else 36.0 * (0.5 + 0.5 * math.cos(math.pi * max(0, d - 0.06) / 0.09))


def tracks(w):
    n = 74
    for k in range(HILLS):
        for i in range(n):
            g = (i + 0.5) / n
            p, f, u, t = rail(k, g)
            a = apart(g)
            for z in ((0,) if a < 1 else (-1, 1)):
                c = p + t * z * a
                w.part = "rail"
                for v in (-1, 1):
                    w.plate(c + t * v * 20 + u * 9, u, f, (9, 10, LONG / n * 1.0), C)
                w.part = "tie"
                w.plate(c, u, t, (15, 9, 62), W.BLUE)
                w.part = "rope"
                w.plate(c + u * 16, u, f, (7, 7, LONG / n * 0.98), A)
        w.part = "leg"
        for i in range(9):
            p, f, u, t = rail(k, (i + 0.5) / 9)
            for v in (-1, 1):
                w.plate(p + t * v * 25 - u * 34, t, W.unit(u + t * v * 0.18), (15, 15, 58), W.BLUE)


def car(w, k, g, hue, z, trim):
    """Built like a stair, so that the floors stay level."""
    p, f, u, t = rail(k, g)
    p = p + t * z * apart(g)
    o = W.unit(np.cross(t, Y))
    o = o if o @ frame(math.tau * k / HILLS + 0.3)[0] > 0 else -o
    for i in range(4):
        c = p + f * (i - 1.5) * 46 + u * 48
        w.part = "car"
        w.plate(c - Y * 24, Y, t, (42, 7, 68), W.BLUE)
        for v in (-1, 1):
            w.plate(c + t * v * 33 - Y * 9, t, Y, (44, 7, 29), hue)
            w.plate(c + t * v * 33 + Y * 32, t, Y, (7, 7, 28), trim)
        w.plate(c + Y * 49, Y, t, (46, 8, 76), hue)
        if i in (0, 3):
            w.plate(c + o * (24 if i else -24) - Y * 7, o, t, (32, 7, 64), hue)
        w.part = "people"
        for v in (-1, 1):
            if (i + k + v) % 3:
                w.plate(c + t * v * 15 + Y * 0, o, Y, (16, 13, 30), trim)
                w.plate(c + t * v * 15 + Y * 24, o, Y, (12, 12, 13), W.BLUE)


def ends(w):
    for k in range(HILLS):
        p, f, u, t = rail(k, 1.0)
        c = p + f * 62 + u * 14
        w.part = "wheel"                                          # the wheel that the rope goes round
        for ring, r, m in ((0, 84, 20), (1, 66, 0)):
            for j in range(m):
                a = math.tau * j / m
                e = f * math.cos(a) + t * math.sin(a)
                w.plate(c + e * r, e, t * math.cos(a) - f * math.sin(a), (18, 13, math.tau * r / m * 0.94), B if j % 4 else C)
        for j in range(6):
            a = math.tau * j / 6
            e = f * math.cos(a) + t * math.sin(a)
            w.plate(c + e * 44, u, e, (13, 12, 58), W.BLUE)
        for g, top in ((1.0, 1), (0.0, 0)):                       # a hall at the top and another at the bottom
            p, f, u, t = rail(k, g)
            o = frame(math.tau * k / HILLS + 0.3)[0]
            c = p + (f * 60 if top else -f * 40)
            w.part = "hall"
            for v in (-1, 1):
                for i in range(3):
                    w.plate(c + t * v * 118 + o * (i - 1) * 74 + Y * 46, t, Y, (24, 14, 140), C if i % 2 else B)
                    w.plate(c + t * v * 60 + o * (i - 1) * 74 + Y * 140, W.unit(Y + t * v * 0.55), t, (68, 9, 138), B if (i + top) % 2 else W.BLUE)
                w.plate(c + t * v * 82 - Y * 26, Y, o, (62, 11, 224), W.BLUE)
                w.sow(c + t * v * 170 - Y * 10, Y, (W.BED, W.CLIMB, W.LEDGE)[k])
            w.part = "people"
            for v in (-1, 1):
                person(w, c + t * v * 80 + o * 40 * v - Y * 20, Y, -t * v, (B, A)[v > 0], (A, C)[v > 0], ((0.3, 0.3), (0.3, 2.8))[top], 0.75)


def town(w):
    """Houses up both sides, each on its own step, and the steps for people who did not wait."""
    for k in range(HILLS):
        o = frame(math.tau * k / HILLS + 0.3)[0]
        for v in (-1, 1):
            for i in range(11):
                g = 0.05 + 0.088 * i
                p, f, u, t = rail(k, g)
                far = 142 + 62 * (i % 2) + (18 if abs(g - 0.5) < 0.16 else 0)
                c = p + t * v * far - u * 24
                tall = 62 + 24 * ((i * 5 + k) % 3)
                w.part = "house"
                hue = (B, C, B, W.BLUE)[(i + k + (v > 0)) % 4]
                for x, y in ((t, o), (-t, o), (o, t), (-o, t)):
                    w.plate(c + x * 32 + Y * tall / 2, x, y, (tall, 9, 58), hue)
                for y in (-1, 1):
                    w.plate(c + t * y * 19 + Y * (tall + 15), W.unit(Y + t * y * 0.85), o, (50, 8, 78), A)
                w.plate(c - Y * 34, Y, t, (76, 60, 76), W.BLUE)
                if i % 3 == 1:
                    w.sow(c + t * v * 62 + Y * 4, Y, (W.BED, W.CLIMB, W.LEDGE)[i % 3])
            w.part = "stair"
            for i in range(38):
                p, f, u, t = rail(k, (i + 0.5) / 38)
                w.plate(p + t * v * (86 + apart((i + 0.5) / 38)) - u * 6, Y, t, (22, 9, 34), A if i % 2 else W.BLUE)


def cars(w):
    for k in range(HILLS):
        g = WHERE[k]
        car(w, k, g, (B, C, B)[k], -1, A)
        car(w, k, 1 - g, (A, A, C)[k], 1, B)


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
    ball(w, 32, 12, lambda lat, q: (C, 0) if int((lat + 1.6) * 8) % 3 == 1 else (W.BLUE, 0))


def build(w):
    cars(w)
    ends(w)
    tracks(w)
    town(w)
    core(w)
    air.fill(w, "case", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="leaf")
    land.first(w, "people", "car", "rope", "wheel", "rail", "tie", "stair", "hall", "house", "leg", "core")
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
    "whole": look(eye(1.35, 880, 640), Y * -20, 108, Y),
    "hill": look(rail(0, 0.5)[0] + rail(0, 0.5)[2] * 330 + rail(0, 0.5)[3] * 420, rail(0, 0.5)[0], 104, Y),
    "meet": look(rail(2, 0.40)[0] + rail(2, 0.4)[2] * 190, rail(2, 0.52)[0] + rail(2, 0.5)[2] * 20, 104, Y),
    "track": look(rail(1, 0.12)[0] + rail(1, 0.1)[2] * 95, rail(1, 0.40)[0] + rail(1, 0.4)[2] * 40, 104, Y),
    "top": look(rail(0, 0.86)[0] + rail(0, 0.8)[2] * 200 + Y * 60, rail(0, 1.0)[0] + Y * 60, 104, Y),
    "down": look(rail(1, 1.0)[0] + rail(1, 1)[2] * 150 + Y * 90, rail(1, 0.5)[0], 106, Y),
}
PARTS = {"nucleus": "Peaks", "membrane": "Shehasletitgrow", "cytoplasm": ("Departures", "even"), "sky": "Neitherletgo"}
FLORA = [
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dimetrodon", "Time", 2), ("Ankylosaur", "Space", 2), ("Kentrosaurus", "Mass", 2), ("Weta", "Charge", 4), ("Tiger", "Space", 2))]
HIVES = []
