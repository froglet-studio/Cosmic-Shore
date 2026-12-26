"""You do not have to if you do not want to.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "queuebehind"
SEED = 2549
NAME = "There Is a Queue Behind You"
DESCRIPTION = "A swimming pool goes out from the core like a brim, with diving towers standing all round it. Every dive is drawn from the board to the water, so you can see the whole of it at once, turn by turn, with the splash at the end. On the highest board of all somebody has got to the end, looked over, and sat down. The queue goes all the way back along the board and down the ladder. Fly over the side and look at the pool from underneath, and it is nothing but legs."
ORIGIN = {
    "maker": "a town with a very deep pool and a brave mayor",
    "today": "there is no down here, so nobody has ever dived",
    "needs": "a tower, some water, and a lifeguard who can count to ten",
}
G0 = 456.0
H = W.frame([-0.30, 0.52, 0.80], [0.90, 0.42, 0.06])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
IN, OUT = 500.0, 1075.0
TOWERS = ((0.0, 560.0, 1), (1.26, 330.0, 0), (2.51, 430.0, 0), (3.77, 260.0, 0), (5.03, 400.0, 0))


def at(e, r, h=0.0):
    g = X * math.cos(e) + Z * math.sin(e)
    return g * r + Y * h, g, Z * math.cos(e) - X * math.sin(e)


def splashes():
    return [at(e + 0.36 + 0.0002 * h, 800)[0] for e, h, sat in TOWERS if not sat] + [at(e - 0.34 - 0.0001 * h, 800)[0] for e, h, sat in TOWERS]


def water(w):
    spots = splashes()
    rows = 13
    for j in range(rows):
        r = IN + (OUT - IN) * (j + 0.5) / rows
        n = round(math.tau * r / 62)
        for i in range(n):
            p, g, f = at(math.tau * (i + 0.5 * (j % 2)) / n, r)
            near = min(np.linalg.norm(p - q) for q in spots)
            ring = near < 190 and math.cos(near / 11.0) > 0.35
            w.part = "water"
            edge = j in (0, rows - 1)
            w.plate(p + Y * (6 * math.cos(near / 11.0) if near < 190 else 0), Y, f, ((OUT - IN) / rows * 0.95, 11, math.tau * r / n * 0.96), C if edge else A if ring else W.BLUE)
            if edge and i % 8 == 3:
                w.sow(p + Y * 8, Y, W.BED)
                w.sow(p - Y * 8, -Y, W.LEDGE)


def tower(w, e, h):
    """A frame on four legs with the board out over the water, and a ladder up the back."""
    c, g, f = at(e, 800)
    w.part = "tower"
    n = round(h / 48)
    for sx in (-1, 1):
        for sz in (-1, 1):
            for j in range(n):
                t = (j + 0.5) / n
                w.plate(c + g * sx * (62 - 14 * t) + f * sz * (52 - 12 * t) + Y * h * t, g, Y, (18, 18, h / n * 0.95), B if j % 2 else W.BLUE)
    for j in range(1, n, 2):
        t = j / n
        for sx in (-1, 1):
            w.plate(c + g * sx * (62 - 14 * t) + Y * h * t, Y, f, (12, 12, 84), W.BLUE)
    w.part = "board"
    for i in range(8):
        w.plate(c + f * (-168 + 48 * i) + Y * (h + 14), Y, f, (92, 12, 46), C if i in (0, 7) else W.BLUE)
    for sx in (-1, 1):
        for i in range(4):
            w.plate(c + f * (-140 + 60 * i) + g * sx * 48 + Y * (h + 82), g, f, (10, 10, 56), B)
            w.plate(c + f * (-140 + 60 * i) + g * sx * 48 + Y * (h + 48), g, Y, (10, 10, 54), B)
    w.part = "ladder"
    m = round(h / 36)
    for j in range(m):
        t = (j + 0.5) / m
        for sx in (-1, 1):
            w.plate(c - f * 208 + g * sx * 36 + Y * (h + 20) * t, f, Y, (9, 9, 34), C)
        w.plate(c - f * 208 + Y * (h + 20) * t, f, g, (9, 9, 58), C)


def diver(w, c, u, side, hue, hat, K, tuck):
    """u is from the feet to the head; side is across the shoulders."""
    side = W.unit(side - u * (side @ u))
    f = np.cross(side, u)
    P = lambda a, b, h: c + (side * a + f * b + u * h) * K
    w.plate(P(0, 0, 0), f, u, (28 * K, 16 * K, 34 * K), hue)
    w.plate(P(0, 0, 28), f, u, (18 * K, 18 * K, 18 * K), hat)
    for z in (-1, 1):
        if tuck:
            w.plate(P(z * 9, 19, -8), side, f - u * 0.1, (12 * K, 12 * K, 22 * K), W.BLUE)
            w.plate(P(z * 9, 25, -26), side, u - f * 0.4, (11 * K, 11 * K, 24 * K), W.BLUE)
            w.plate(P(z * 21, 14, 4), side, f - u * 0.5, (8 * K, 8 * K, 30 * K), hue)
        else:
            w.plate(P(z * 8, 0, -39), side, u, (12 * K, 12 * K, 42 * K), W.BLUE)
            w.plate(P(z * 17, 0, 34), side, u - side * z * 0.25, (8 * K, 8 * K, 40 * K), hue)


def splash(w, p):
    w.part = "splash"
    g = W.unit(p - Y * (p @ Y))
    f = np.cross(Y, g)
    for ring, (q, h, m) in enumerate(((26, 96, 9), (50, 58, 14))):
        for i in range(m):
            a = math.tau * (i + 0.5 * ring) / m
            d = g * math.cos(a) + f * math.sin(a)
            for j in range(2):
                w.plate(p + d * (q + 13 * j) + Y * (14 + h * (j + 0.5) / 2), W.unit(d - Y * 0.3), Y + d * 0.35, (15 - 4 * j, 7, h / 2 * 0.92), A if (i + j) % 2 else W.BLUE)
            if i % 2:
                w.plate(p + d * (q + 28) + Y * (h + 24), d, Y, (9, 9, 9), A)


def dives(w):
    K = 1.55
    for k, (e, h, sat) in enumerate(TOWERS):
        for way in ((1, -1) if not sat else (-1, )):
            tip = at(e, 800, h + 30)[0]
            c, g, f = at(e, 800)
            hue, hat = ((A, C), (B, A), (C, B), (A, B), (B, C))[k]
            if way < 0:
                hue, hat = hat, hue
            a0 = tip + f * way * (226 if way > 0 else 262)
            a1 = [q for q in splashes()][(k - 1) if way > 0 else 4 + k]
            m = max(5, round(h / 62))
            for i in range(m):
                t = (i + 0.4) / m
                p = a0 + (a1 - a0) * t + Y * (0.0 + 260 * t * (1 - t))
                turn = math.pi * (2 * (k % 2) + 1) * min(1.0, t * 1.12)
                u = Y * math.cos(turn) + f * way * math.sin(turn)
                w.part = "people"
                if (p @ Y) > 78:
                    diver(w, p, u, g, hue, hat, K, 0.18 < t < 0.72)
            splash(w, a1)


def queue(w):
    """Everybody who is waiting, and the one they are waiting for."""
    w.part = "people"
    K = 1.55
    e, h, sat = TOWERS[0]
    c, g, f = at(e, 800)
    p = c + f * 176 + Y * (h + 20)
    P = lambda a, b, z: p + (g * a + f * b + Y * z) * K
    w.plate(P(0, 0, 18), f, Y, (30 * K, 17 * K, 34 * K), C)
    w.plate(P(0, 2, 46), f, Y, (18 * K, 18 * K, 18 * K), B)
    for z in (-1, 1):
        w.plate(P(z * 9, 22, 6), Y, f, (12 * K, 12 * K, 30 * K), W.BLUE)
        w.plate(P(z * 9, 36, -14), f, Y, (11 * K, 11 * K, 32 * K), W.BLUE)
        w.plate(P(z * 25, 4, 10), g, Y, (8 * K, 8 * K, 34 * K), C)
    for i in range(4):
        person(w, c + f * (96 - 76 * i) + Y * (h + 21), Y, f, (A, B, C)[i % 3], (B, C, A)[i % 3], ((1.6, 0.3), (0.3, 0.3), (0.3, 1.5), (2.2, 0.3))[i], 1.45)
    for i in range(4):                                           # on the ladder
        person(w, c - f * 236 + Y * (h - 150 - 118 * i), Y, f, (C, A, B)[i % 3], (A, B, C)[i % 3], (2.0, 1.5), 1.05)
    for i in range(3):
        person(w, c - f * (300 + 74 * i) + Y * 8, Y, f, (B, C, A)[i % 3], (A, B, C)[i % 3], (0.3, 0.3), 1.45)
    for i, (e, h, sat) in enumerate(TOWERS[1:]):                 # and one ready on each of the others
        c, g, f = at(e, 800)
        person(w, c - f * 60 + Y * (h + 21), Y, f, (A, B, C)[i % 3], (C, A, B)[i % 3], (0.4, 2.5), 1.45)


def swimmers(w):
    w.part = "people"
    K = 1.7
    for i in range(26):
        e = 0.13 + math.tau * i / 26
        r = 560 + 450 * ((i * 11 % 26) / 26)
        p, g, f = at(e, r)
        if min(np.linalg.norm(p - q) for q in splashes()) < 95 or min(np.linalg.norm(p - at(t[0], 800)[0]) for t in TOWERS) < 125:
            hue = None
        else:
            hue = (A, B, C)[i % 3]
            w.plate(p + Y * 22 * K, f, Y, (18 * K, 18 * K, 18 * K), W.BLUE)          # heads above
            w.plate(p + Y * 34 * K, Y, f, (21 * K, 8 * K, 22 * K), hue)
        kick = 0.45 * math.sin(2.1 * i)
        w.plate(p - Y * 24 * K, f, Y, (30 * K, 17 * K, 30 * K), hue or (B, C, A)[i % 3])
        for z in (-1, 1):
            v = W.unit(-Y + f * kick * z + g * z * 0.22)
            w.plate(p - Y * 39 * K + g * z * 9 * K + v * 15 * K, g, v, (12 * K, 12 * K, 28 * K), hue or W.BLUE)
            v2 = W.unit(-Y + f * (kick * z - 0.55))
            w.plate(p - Y * 39 * K + g * z * 9 * K + v * 30 * K + v2 * 15 * K, g, v2, (11 * K, 11 * K, 28 * K), hue or W.BLUE)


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
    """The beach ball belongs to somebody else; this is the clock everybody swims by."""
    def hue(lat, q):
        k = int(q / math.tau * 12)
        if abs(abs(lat) - 0.95) < 0.06:
            return C, 5
        x = (q / math.tau * 12) % 1.0
        if 0.50 < abs(lat) < 0.86 and 0.20 < x < 0.80:
            return (B if k % 3 == 0 else A), 5
        return W.BLUE, 0
    ball(w, 36, 60, hue)
    w.part = "hand"
    for up in (1, -1):
        for a, l, t in ((0.5, 300, B), (2.4, 400, C)):
            v = X * math.cos(a) + Z * math.sin(a)
            for i in range(8):
                d = W.unit(Y * up + v * math.tan(l / G0 * 0.9) * (i + 0.5) / 8)
                w.plate(d * (G0 + 14), d, v - d * (v @ d), (30, 11, l / 8 * 0.95), t)


def build(w):
    queue(w)
    dives(w)
    swimmers(w)
    for e, h, sat in TOWERS:
        tower(w, e, h)
    core(w)
    water(w)
    land.first(w, "people", "hand", "board", "ladder", "splash", "tower", "core", "water")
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
    "whole": look(Y * 800 + at(0.7, 700)[0], at(0.7, 60)[0] + Y * 60, 98),
    "queue": look(at(0.36, 930, 760)[0], at(0.0, 800, 560)[0], 90),
    "dive": look(at(2.95, 1010, 330)[0], at(2.78, 800, 210)[0], 92),
    "splash": look(at(1.62, 1010, 170)[0], at(1.80, 800, 60)[0], 90),
    "legs": look(at(4.2, 1000, -230)[0], at(4.9, 760, -50)[0], 94, -Y),
    "ladder": look(at(-0.62, 960, 170)[0], at(-0.20, 790, 330)[0], 92),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Ripples", "cytoplasm": ("Boat", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "Lotus", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "SeaPen", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "GiantKelp", "element": "Space", "count": 3, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Dragonfly", "Time", 4), ("Firefly", "Charge", 4), ("Ray", "Mass", 3))]
HIVES = []
