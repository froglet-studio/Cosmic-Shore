"""A river with the sea coming up it, all in one wave.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "comesbackup"
SEED = 3201
NAME = "Twice a Year It Changes Its Mind"
DESCRIPTION = "All day and all night the river goes down to the sea, and nobody thinks anything of it. Then the moon gets everything lined up, and the sea comes in faster than the river can get out of the way, and there is one long step of water, from bank to bank, going uphill. It has smaller ones following it in a row. You can hear it for a quarter of an hour first. The people who know about it have been standing in the cold since five with a board under one arm. The cows on the bank have seen it before, and they have moved back. Get down behind the first one and follow it up, right round, past the church."
ORIGIN = {
    "maker": "the moon, a wide mouth and a narrow throat",
    "today": "a river between banks it has cut for itself",
    "needs": "water that can stand up and keep walking",
}
G0 = 456.0
BANK = 690.0
H = W.frame([0.30, 0.55, 0.78], [-0.24, 0.87, -0.43])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

FRONT = 0.55                       # where the wave is now, going round


def bed(q):
    """The middle of the river, as a height above the waist, and how wide it is."""
    return 0.30 * math.sin(q) + 0.13 * math.sin(2 * q + 0.6), 0.27 + 0.05 * math.sin(2 * q + 2.0)


def at(q, lat, r):
    return ((X * math.cos(q) + Z * math.sin(q)) * math.cos(lat) + Y * math.sin(lat)) * r


def frame(q, x, r):
    """x across the river, from -1 at one bank to 1 at the other."""
    m, half = bed(q)
    p = at(q, m + x * half, r)
    u = W.unit(p)
    v = W.unit(at(q + 0.01, bed(q + 0.01)[0] + x * bed(q + 0.01)[1], r) - p)
    s = np.cross(u, v)
    if s @ (at(q, m + (x + 0.1) * half, r) - p) < 0:
        s = -s
    return p, u, v, s


def back(q):
    """How far behind the front a place is; the front itself bends, late at the edges."""
    return (FRONT - q) % math.tau


def level(q, x):
    """How high the water stands: low in front, one great step, and a row of smaller ones after."""
    b = back(q - 0.16 * x * x)
    if b > math.tau - 0.45 or b > 4.4:
        return 0.0
    big = 88 * math.exp(-b * 0.42)
    return big * (0.62 + 0.55 * math.cos(b * 13.5) * math.exp(-b * 0.55)) * min(1, b / 0.035 + 0.15)


def water(w):
    n = 108
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        half = bed(q)[1]
        for j in range(7):
            x = (j - 3) / 3.4
            h = level(q, x)
            low = h == 0.0
            if low and (i + j) % 2 and abs(x) > 0.3:
                continue
            r = 505 + h
            p, u, v, s = frame(q, x, r)
            h2, h1 = level(q + 0.022, x), level(q - 0.022, x)
            t = max(-0.9, min(0.9, (h2 - h1) / (0.044 * 520)))
            w.part = "water"
            w.plate(p, u - v * t, v + u * t, (half * 2 / 7 * r * 0.93, 11, math.tau * r / n * math.hypot(1, t) * 0.93), A if h > 40 or (low and j in (1, 5)) else W.BLUE)
    w.part = "face"                                               # the step itself, and what is falling off it
    for j in range(21):
        x = (j - 10) / 10.6
        q = FRONT + 0.16 * x * x + 0.005
        for g in range(3):
            p, u, v, s = frame(q + 0.018 * (2 - g) ** 1.4 * 0.6, x, 512 + 34 * g)
            w.plate(p, v + u * (0.5 - 0.35 * g), u - v * (0.5 - 0.35 * g), (2 * bed(q)[1] * 530 / 21 * 0.95, 14, 38), A if g else W.BLUE)
        p, u, v, s = frame(q + 0.004, x, 618 + 7 * math.sin(3 * j))
        w.plate(p, u + v * 0.5, v - u * 0.5, (22, 15, 40), W.BLUE if j % 2 else A)
        if abs(x) > 0.72:                                         # and breaking against the banks
            for g in range(4):
                p, u, v, s = frame(q - 0.03 * g, x * 1.03, 628 + 22 * math.sin(2.2 * g + j))
                w.plate(p, u + s * x * 0.7, v + u * math.sin(g), (24, 14, 34), W.BLUE if g % 2 else A)


def banks(w):
    """Shelves of red mud going up on both sides, each the line of an old flood."""
    n = 96
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        for z in (-1, 1):
            for g in range(5):
                t = g / 4
                x = z * (1.06 + 0.62 * t ** 1.3 + 0.05 * math.sin(5 * q + z + g))
                r = 480 + (BANK - 480) * ((g + 0.5) / 5) ** 0.85
                p, u, v, s = frame(q, x, r)
                w.part = "bank"
                w.plate(p, u * (0.5 + 0.5 * t) - s * z * (1 - 0.3 * t), v, (58, 11, math.tau * r / n * math.cos(bed(q)[0]) * 0.97), (C, W.BLUE, B, C, W.BLUE)[g])


def fields(w):
    """Flat on top, in strips, up to where it is too steep to plough."""
    w.part = "field"
    n = 34
    for z in (-1, 1):
        for g in range(5):
            for i in range(n):
                q = math.tau * (i + 0.5 * (g % 2)) / n
                m, half = bed(q)
                lat = m + z * (half * 1.74 + 0.05 + 0.135 * (g + 0.5))
                if abs(lat) > 1.32:
                    continue
                p = at(q, lat, BANK - 2 - 14 * g)
                u = W.unit(p)
                v = W.unit(at(q + 0.01, lat, BANK) - at(q, lat, BANK))
                wide = math.tau * math.cos(lat) * BANK / n
                k = (i // 3 + 2 * g + (z > 0)) % 4
                if k == 3:
                    if i % 2 == 0:
                        w.sow(p, u, (W.BED, W.CLIMB, W.LEDGE)[(i // 2 + g) % 3])
                    w.plate(p, u, v, (74, 10, wide * 0.94), W.BLUE)
                    continue
                for a in range(3):
                    w.plate(p + np.cross(u, v) * (a - 1) * 29, u, v, (21, 12 + 5 * (a == 1), wide * 0.94), (A, C, W.BLUE)[k] if a != 1 else W.BLUE)


def riders(w):
    w.part = "people"
    for k in range(8):
        x = (k - 3.5) / 4.6
        q = FRONT + 0.16 * x * x + 0.022
        p, u, v, s = frame(q, x, 583)
        n = W.unit(u + v * 0.55)
        f = W.unit(v - u * 0.45)
        w.part = "board"
        w.plate(p + n * 12, n, f + s * 0.25 * math.sin(k), (25, 7, 104), (C, B)[k % 2])
        w.part = "people"
        if k == 5:                                                # one who is not on it any more
            person(w, p + u * 84 - v * 30, -u + v * 0.4, s, A, C, (2.6, 2.6), 1.1)
        else:
            person(w, p + n * 17, W.unit(u + v * 0.12 + s * 0.2 * math.sin(2 * k)), s * (1 if k % 2 else -1), (B, A, C)[k % 3], (C, B, A)[k % 3], (1.6, 1.9), 1.1)
    for k in range(12):                                           # on the bank, cold
        q = FRONT + 0.55 - 0.13 * (k // 2) + 0.02 * k
        z = 1 if k % 2 else -1
        p, u, v, s = frame(q, z * 1.83, BANK + 6)
        person(w, p, u, -s * z - v * 0.5, (A, B, C)[k % 3], (C, A, B)[k % 3], ((0.3, 0.3), (2.7, 0.3), (1.4, 0.3))[k % 3], 1.1)


def farm(w):
    w.part = "cow"
    for k in range(9):
        q = FRONT + 0.9 + 0.47 * k
        z = 1 if k % 3 else -1
        p, u, v, s = frame(q, z * 2.05, BANK + 2)
        f = W.unit(-s * z + v * 0.6 * math.sin(k))
        x = np.cross(u, f)
        P = lambda a, b, c: p + (x * a + f * b + u * c) * 1.25
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(P(8 * a, 17 * b, 11), f, u, (7, 7, 24), W.BLUE)
        for b in range(3):
            w.plate(P(0, (b - 1) * 18, 33), u, f, (30, 30, 21), C if b != 1 else W.BLUE)
        w.plate(P(0, 39, 43), f, u, (17, 22, 20), C)
        for a in (-1, 1):
            w.plate(P(13 * a, 36, 53), f, x + u * 0.5 * a, (5, 5, 14), B)
    w.part = "church"
    for k, q in enumerate((FRONT + 1.35, FRONT + 3.5)):
        z = -1 if k else 1
        p, u, v, s = frame(q, z * 2.35, BANK - 4)
        P = lambda a, b, c: p + s * a + v * b + u * c
        for g in range(4):
            for j in range(4):
                a = math.tau * j / 4
                o = s * math.cos(a) + v * math.sin(a)
                w.plate(P(0, -62, 20 + 38 * g) + o * 27, o, u, (48, 10, 36), B if g % 2 else W.BLUE)
        for g in range(3):
            for j in range(4):
                a = math.tau * j / 4
                o = s * math.cos(a) + v * math.sin(a)
                w.plate(P(0, -62, 172 + 30 * g) + o * 21 * (1 - g / 3), o + u * 0.25, u - o * 0.25, (44 * (1 - g / 3.2), 9, 31), C)
        for a in (-1, 1):
            for b in range(4):
                w.plate(P(36 * a, -12 + 34 * b, 28), s, u, (32, 9, 54), B if b % 2 else W.BLUE)
                w.plate(P(21 * a, -12 + 34 * b, 74), s * a + u * 0.8, u - s * a * 0.8, (32, 9, 58), C)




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
    ball(w, 34, 11, lambda lat, q: (W.BLUE, 0))


def build(w):
    riders(w)
    farm(w)
    water(w)
    banks(w)
    fields(w)
    core(w)
    land.first(w, "people", "board", "cow", "church", "face", "water", "bank", "field", "core")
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




def on(q, x, r, q2, x2, r2, fov):
    p, u, v, s = frame(q, x, r)
    return look(p, frame(q2, x2, r2)[0], fov, u)


SHOTS = {
    "whole": look(at(FRONT + 0.35, 0.62, 1120), at(FRONT - 0.1, 0.10, 420), 104, Y),
    "coming": on(FRONT + 0.62, 0.1, 630, FRONT, 0.0, 560, 92),
    "behind": on(FRONT - 0.62, -0.2, 690, FRONT + 0.1, 0.05, 580, 102),
    "bank": on(FRONT + 0.30, 1.55, 790, FRONT + 0.02, 0.2, 560, 100),
    "church": on(FRONT + 0.95, 0.0, 640, FRONT + 1.6, 1.0, 660, 106),
    "above": look(at(FRONT - 1.4, 0.15, 1000), at(FRONT - 0.7, 0.1, 480), 104, Y),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Greatwave", "cytoplasm": ("Copepod", "layers"), "sky": "Wideopen"}
FLORA = [
    {"species": "SeaHolly", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Space", 4), ("FeatherStar", "Mass", 4), ("Hapalochlaena", "Charge", 4), ("Delphinapterus", "Time", 2), ("Flounder", "Mass", 4))]
HIVES = []
