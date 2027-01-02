"""A palm house, all ribs and hoops, with a palm in it that has got to the roof.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "touchingtheroof"
SEED = 3490
NAME = "It Is Touching the Roof"
DESCRIPTION = "It is snowing outside, and in here it is Borneo. Please shut the door. The whole house is iron ribs and glass, like a ship upside down, and there are pipes under the floor, and it drips. You can go up the stairs that wind and walk round the top, in among the leaves, where the birds would be. The palm by the stairs came in a pot, on a lap, on a train. That was a hundred and thirty years ago, and there was a meeting last week, because now it is touching the roof. It cannot be cut shorter. It only has the one end. They could make the house taller. Nobody at the meeting looked at anybody else, and somebody said that it was a very nice palm."
ORIGIN = {
    "maker": "somebody who came home on a train with a pot",
    "today": "ribs and hoops, and pipes under the floor",
    "needs": "one more leaf",
}
G0 = 456.0
H = W.frame([0.20, 0.95, 0.24], [0.96, -0.12, -0.25])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


RIBS = 20
SKIN = 1066.0
WALK = 846.0                      # how far out the high walk is, and how high
HIGH = 210.0


def hull(lat):
    """The section of the house: straight at the foot, then round, then a lantern."""
    return at(0, SKIN, lat)


def house(w):
    for k in range(RIBS):
        q = math.tau * k / RIBS
        o, t = frame(q)
        w.part = "rib"
        n = 15
        for i in range(n):
            lat = -0.42 + 1.78 * (i + 0.5) / n
            d = o * math.cos(lat) + Y * math.sin(lat)
            up = Y * math.cos(lat) - o * math.sin(lat)
            w.plate(d * SKIN, t, up, (28, 13, 1.78 * SKIN / n * 0.97), B)
        if k % 2:
            continue
    w.part = "hoop"
    for j, lat in enumerate((-0.42, -0.14, 0.14, 0.42, 0.70, 0.96, 1.18)):
        r = SKIN * math.cos(lat)
        for k in range(RIBS):
            m = 3 if lat < 0.6 else 2 if lat < 1.0 else 1
            for i in range(m):
                q = math.tau * (k + (i + 0.5) / m) / RIBS
                o, t = frame(q)
                d = o * math.cos(lat) + Y * math.sin(lat)
                w.plate(d * SKIN, d, t, (15, 11, math.tau * r / RIBS / m * 0.92), W.BLUE if j % 3 else C)
    w.part = "lantern"                                            # the little house on the top
    for k in range(12):
        o, t = frame(math.tau * k / 12)
        w.plate(o * 226 + Y * (SKIN * math.sin(1.36) + 4), Y, t, (32, 20, 112), C)


def gallery(w):
    w.part = "walk"
    n = 84
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        o, t = frame(q)
        for z in (0, 1):
            w.plate(o * (WALK + 40 * z) + Y * HIGH, Y, t, (37, 9, math.tau * (WALK + 20) / n * 0.95), C)
        w.plate(o * (WALK - 24) + Y * (HIGH + 44), Y, t, (8, 8, math.tau * WALK / n * 0.95), W.BLUE)
        if i % 3 == 0:
            w.plate(o * (WALK - 24) + Y * (HIGH + 23), t, Y, (8, 8, 32), W.BLUE)
        if i % 7 == 3:                                            # brackets out to the ribs
            for g in range(3):
                w.plate(o * (WALK + 84 + 46 * g) + Y * (HIGH - 10 - 24 * g), t, W.unit(o - Y * 0.5), (14, 12, 48), B)
        if i % 9 == 4:
            w.sow(o * (WALK + 40) + Y * (HIGH + 7), Y, (W.BED, W.CLIMB, W.LEDGE)[i // 9 % 3])


STAIRS = (0.62, 3.76)


def stairs(w):
    """Two that wind, from the floor to the walk."""
    w.part = "stair"
    for q0 in STAIRS:
        o, t = frame(q0)
        c = o * (WALK - 94)
        y0 = -330
        n = 46
        for i in range(n):
            a = 0.40 * i
            y = y0 + (HIGH - y0) * (i + 0.5) / n
            e = o * math.cos(a) + t * math.sin(a)
            g = t * math.cos(a) - o * math.sin(a)
            w.plate(c + e * 40 + Y * y, Y, e, (27, 7, 48), C)
            w.plate(c + e * 67 + Y * (y + 32), W.unit(e), W.unit(g + Y * 0.42), (8, 7, 30), W.BLUE)
        for h in range(9):
            w.plate(c + Y * (y0 + (HIGH - y0) * (h + 0.5) / 9), o, Y, (17, 17, (HIGH - y0) / 9 * 0.95), B)


def palm(w, foot, up, tall, hue, leaves=9, size=1.0, bend=0.0, side=None):
    x, y = W.tangent_pair(up)
    side = x if side is None else side
    w.part = "trunk"
    m = max(3, round(tall / 40))
    p = foot
    for i in range(m):
        d = W.unit(up + side * bend * (i + 0.5) / m)
        q = p + d * tall / m
        w.plate((p + q) / 2, W.unit(np.cross(d, y)), d, (24 * size * (1 - 0.3 * i / m), 22 * size, tall / m * 0.94), W.BLUE if i % 2 else B)
        p = q
    w.part = "leaf"
    for j in range(leaves):
        a = math.tau * j / leaves + 0.3 * (j % 2)
        e = x * math.cos(a) + y * math.sin(a)
        s = y * math.cos(a) - x * math.sin(a)
        lift = 0.75 if j % 2 else 0.25
        c = p + e * 12 * size
        for g in range(5):                                        # each leaf goes out, and over, and down
            d = W.unit(e + up * (lift - 0.36 * g))
            b = c + d * 34 * size
            wide = (17, 33, 37, 29, 14)[g] * size
            for z in (-1, 1):
                w.plate((c + b) / 2 + s * z * wide * 0.5, W.unit(np.cross(s, d) * (-1) + s * z * 0.35), W.unit(d + s * z * 0.25), (wide * 0.92, 6, 33 * size), hue)
            c = b
    return p


def garden(w):
    o, t = frame(STAIRS[0] + 0.34)                                # the one that they had the meeting about
    palm(w, o * (G0 + 2), W.unit(o + Y * 0.42), 505, C, 12, 1.55, 0.35, Y)
    rng = 0
    for i, d in enumerate(W.fibonacci(44)):
        d = np.asarray(d, float)
        if d @ W.unit(o + Y * 0.1) > 0.80 or abs(d[1]) > 0.93:
            continue
        near = min(np.linalg.norm(d * 640 - frame(q0)[0] * 700) for q0 in STAIRS)
        if near < 175:
            continue
        if i % 3 == 0:
            palm(w, d * (G0 + 2), d, 150 + 70 * (i % 4), A, 8, 1.05, 0.3 * math.sin(i))
        elif i % 3 == 1:                                          # a banana, which is all leaves
            x, y = W.tangent_pair(d)
            w.part = "leaf"
            for j in range(6):
                a = math.tau * j / 6 + i
                e = x * math.cos(a) + y * math.sin(a)
                s = y * math.cos(a) - x * math.sin(a)
                c = d * (G0 + 8) + e * 8
                for g in range(4):
                    v = W.unit(d * (1.5 - 0.55 * g) + e * (0.35 + 0.2 * g))
                    w.plate(c + v * 23, W.unit(np.cross(s, v)), v, ((13, 38, 42, 24)[g], 6, 44), A)
                    c = c + v * 45
        else:                                                     # a pot, with something in flower in it
            x, y = W.tangent_pair(d)
            w.part = "pot"
            for h in range(2):
                w.plate(d * (G0 + 14 + 24 * h), d, x, (44 + 16 * h, 22, 44 + 16 * h), B)
            for j in range(5):
                a = math.tau * j / 5
                e = x * math.cos(a) + y * math.sin(a)
                w.plate(d * (G0 + 76) + e * 17, W.unit(e + d * 0.4), d, (18, 6, 52), A)
            w.plate(d * (G0 + 112), d, x, (30, 14, 30), C)


def folk(w):
    w.part = "people"
    for i, (dq, arms, size) in enumerate(((0.20, (0.3, 2.8), 1.0), (0.30, (0.3, 0.3), 1.0), (0.42, (1.4, 1.4), 1.0), (0.54, (0.3, 0.3), 0.8), (2.4, (0.3, 2.7), 1.0), (4.2, (1.4, 0.3), 1.0))):
        o, t = frame(STAIRS[0] + dq + 0.02)                       # the meeting, on the walk
        person(w, o * (WALK + 26) + Y * (HIGH + 6), Y, -o, (B, A, W.BLUE)[i % 3], (A, B, A)[i % 3], arms, size)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int(q * 32 / math.tau) % 4 else (C, 0))


def build(w):
    folk(w)
    garden(w)
    stairs(w)
    gallery(w)
    house(w)
    core(w)
    land.first(w, "people", "leaf", "trunk", "stair", "walk", "pot", "lantern", "rib", "hoop", "core")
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
    "whole": look(eye(2.04, 900, 560), Y * 20, 110, Y),
    "walk": look(at(0.25, 880, 0.36), at(1.15, 800, 0.24), 106, Y),
    "palm": look(at(1.55, 700, 0.10), at(0.96, 800, 0.42), 106, Y),
    "stairs": look(at(0.05, 720, -0.10), at(0.62, 740, 0.0), 104, Y),
    "roof": look(at(3.0, 620, -0.10), Y * 900 + at(1.0, 300, 0), 110, at(3.0, 1, 0) * -1),
    "floor": look(at(4.6, 600, -0.45), at(5.4, 560, -0.05), 106, at(5.0, 1, -0.2)),
}
PARTS = {"nucleus": "Bells", "membrane": "Palacebyelephant", "cytoplasm": ("Tropical", "even"), "sky": "Nothingtoday"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Space", 2), ("Dachshund", "Mass", 4), ("Greyhound", "Charge", 4), ("Harvestman", "Time", 4), ("Dryocopus", "Time", 4))]
HIVES = []
