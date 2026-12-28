"""A wheel with two baskets that lifts whole boats, and weighs the same on both sides.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "weighsthesame"
SEED = 3460
NAME = "It Weighs the Same with a Boat In"
DESCRIPTION = "There is a canal at the top of the hill and a canal at the bottom, and there is a wheel in between with a bath on each side of it. You go into the bath in your boat, and they shut the door. Now this side has got a boat in it, and you would think that it would be heavier. It is not. When a boat goes into a bath it pushes out as much water as it weighs, exactly, every time, and the water goes back in the canal. So the two sides always weigh the same, even if one of them has a boat in it and the other has two ducks, and the whole thing can be turned with about as much work as it takes to boil eight kettles. Go up with the boat, and out along the high canal."
ORIGIN = {
    "maker": "a clever old man in a bath",
    "today": "two sides that always weigh the same",
    "needs": "somebody who wants to go up, and somebody who wants to come down",
}
G0 = 456.0
H = W.frame([0.18, 0.95, 0.26], [0.95, -0.12, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


N = 4                             # wheels, all on the one ball, a quarter of the way apart
MIDDLE = 772.0                    # how far out the axle is
ARM = 196.0


def place(k):
    """Middle of a wheel, up, along the canal, and across. The axle lies along the canal."""
    q = math.tau * k / N
    o, t = frame(q)
    return o * MIDDLE, o, t, Y


def bath(w, c, u, f, s, hue, boat):
    """A bath with its water, always level, and what is in it."""
    w.part = "bath"
    L = 236.0
    m = 5
    for g in range(m):
        x = f * L * ((g + 0.5) / m - 0.5)
        w.plate(c + x - u * 30, u, f, (92, 11, L / m * 0.96), hue)
        for z in (-1, 1):
            w.plate(c + x + s * z * 51 - u * 4, s, f, (56, 10, L / m * 0.96), hue)
    for z in (-1, 1):
        w.plate(c + f * z * (L / 2 + 5) - u * 6, f, s, (50, 9, 92), C if hue != C else A)
    w.part = "water"
    for g in range(m):
        for z in (-1, 1):
            w.plate(c + f * L * ((g + 0.5) / m - 0.5) + s * z * 23 - u * 6, u, f, (42, 8, L / m * 0.94), A)
    if boat:
        barge(w, c + u * 3, u, f, s, boat)
    else:
        for z in (-1, 1):                                         # two ducks
            p = c + f * z * 34 + s * z * 9 + u * 7
            w.part = "duck"
            w.plate(p, u, f, (15, 13, 27), C)
            w.plate(p + u * 14 + f * 11, u, f, (10, 13, 11), B)


def barge(w, c, u, f, s, hue):
    w.part = "boat"
    for z in (-1, 1):
        for g in (-1, 0, 1):
            w.plate(c + s * z * 23 + f * g * 56 + u * 7, s, f, (24, 7, 54), hue)
        w.plate(c + s * z * 11 + f * 98 + u * 8, W.unit(s * z + f * 0.6), W.unit(f - s * z * 0.6), (24, 7, 32), hue)
    w.plate(c + u * 22 - f * 12, u, f, (40, 26, 118), C if hue != C else B)
    w.plate(c + u * 38 - f * 12, u, f, (46, 5, 124), W.BLUE)
    for g in range(3):
        w.plate(c + u * 47 + f * (30 - 40 * g), u, f, (11, 13, 11), hue)
    w.part = "people"
    person(w, c - f * 88 + u * 6, u, f, C, hue, (1.4, 0.3), 0.5)


def wheels(w):
    for k in range(N):
        c, u, f, s = place(k)
        turn = (0.5, 1.15, 1.75, 2.5)[k]                          # each is at a different place in its turn
        e = u * math.cos(turn) + s * math.sin(turn)               # from the middle to one bath
        g_ = s * math.cos(turn) - u * math.sin(turn)
        for z in (-1, 1):
            face = c + f * z * 142
            w.part = "hoop"
            n = 30
            for i in range(n):
                q = math.tau * i / n
                o = u * math.cos(q) + s * math.sin(q)
                w.plate(face + o * (ARM + 78), o, s * math.cos(q) - u * math.sin(q), (24, 16, math.tau * (ARM + 78) / n * 0.96), B)
            w.part = "arm"
            for side in (-1, 1):                                  # the arms have beaks, one each way
                for j in range(6):
                    r = 26 + 44 * j
                    w.plate(face + e * side * r + g_ * side * (4 + 0.0035 * r * r * 0.1), f, e, (84 - 5 * j, 18, 42), C)
                w.plate(face + e * side * 226 + g_ * side * 62, f, W.unit(g_ * side + e * side * 0.3), (27, 14, 66), C)
        w.part = "axle"
        for i in range(8):
            q = math.tau * i / 8
            o = u * math.cos(q) + s * math.sin(q)
            for x in range(-2, 3):
                w.plate(c + o * 29 + f * x * 53, o, f, (22, 9, 50), W.BLUE if x % 2 else C)
        for side in (1, -1):
            bath(w, c + e * side * ARM * 0.86, u, f, s, (B, A)[side > 0], (C, B, C, B)[k] if side > 0 else (None, C, None, A)[k])


def canals(w):
    """The high one on its legs from wheel to wheel, and the low one on the ground."""
    for k in range(N):
        q0, q1 = math.tau * k / N + 0.27, math.tau * (k + 1) / N - 0.27
        for part, r, hue in (("high", MIDDLE + 150, A), ("low", G0 + 22, A)):
            n = round((q1 - q0) * r / 50)
            for i in range(n):
                q = q0 + (q1 - q0) * (i + 0.5) / n
                o, t = frame(q)
                L = (q1 - q0) * r / n * 0.97
                w.part = part
                for z in (-1, 0, 1):
                    w.plate(o * r + Y * z * 33, o, t, (31, 9, L), hue if (i + z) % 5 else W.BLUE)
                for z in (-1, 1):
                    w.plate(o * (r + 6) + Y * z * 57, Y, t, (30, 11, L), W.BLUE if i % 3 else B)
                if part == "high" and i % 4 == 2:
                    w.part = "leg"
                    for z in (-1, 1):
                        m = 7
                        for g in range(m):
                            rr = G0 + 4 + (r - 14 - G0) * (g + 0.5) / m
                            w.plate(o * rr + Y * z * 44, t, o, (17, 17, (r - 14 - G0) / m * 0.96), B)
        q = (q0 + q1) / 2
        o, t = frame(q)
        barge(w, o * (MIDDLE + 160), o, t, np.cross(o, t), (C, B, C, B)[k])
        barge(w, o * (G0 + 32) + t * 60, o, -t, np.cross(o, -t), (B, C, B, C)[k])


def folk(w):
    w.part = "people"
    for i, (q, lat, arms) in enumerate(((0.55, 0.42, (2.8, 0.3)), (1.9, -0.45, (0.3, 0.3)), (3.3, 0.5, (1.5, 1.5)), (5.2, -0.4, (0.3, 2.8)))):
        c = at(q, G0 + 3, lat)
        person(w, c, W.unit(c), frame(q)[1] * (1 if i % 2 else -1), (B, A, C)[i % 3], (C, B, A)[i % 3], arms, 1.2)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((abs(lat) + 0.1 * math.sin(4 * q)) * 9) % 4 != 3 else (C, 0))


def build(w):
    folk(w)
    wheels(w)
    canals(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "duck", "boat", "arm", "bath", "water", "axle", "hoop", "high", "low", "leg", "core")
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
    "whole": look(at(0.5, 1150, 0.62), at(0.4, 300, 0.0), 106, Y),
    "wheel": look(at(-0.62, 880, 0.42), at(0.0, 770, 0.0), 98, at(-0.2, 1, 0)),
    "face": look(at(0.42, 800, 0.10), at(0.0, 780, 0.0), 104, at(0.2, 1, 0)),
    "canal": look(at(0.9, 1030, 0.05), at(1.5, 860, 0.0), 102, at(1.2, 1, 0)),
    "below": look(at(2.3, 560, -0.38), at(1.7, 760, 0.0), 106, at(2.0, 1, 0)),
    "bath": look(at(3.35, 1010, 0.36), at(3.14, 800, 0.0), 96, at(3.2, 1, 0)),
}
PARTS = {"nucleus": "Seesaw", "membrane": "Bothends", "cytoplasm": ("Cleanandjerk", "even"), "sky": "Likeitnoted"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argyroneta", "Charge", 4), ("Phoenicopterus", "Time", 4), ("Gerris", "Space", 4), ("Chelodina", "Mass", 4), ("Clawfish", "Space", 4))]
HIVES = []
