"""A field of mirrors that all put the sun in one place, except one.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "ontheicelolly"
SEED = 3118
NAME = "One of Them Is on the Ice Lolly"
DESCRIPTION = "There is one tall tower and a field of mirrors all round it, and every mirror is tilted by exactly the right amount to throw its piece of the sun at the top of the tower. No two are tilted alike. That is a hundred and six suns in one spot, and it glows. Fly up the inside of the cone of light. One mirror, near the edge, has been knocked by a ladder, and a boy is standing on the dark side of the tower wondering why his ice lolly has gone."
ORIGIN = {
    "maker": "people who wanted the sun somewhere else",
    "today": "light here goes where it was going",
    "needs": "mirrors that each work out their own angle",
}
G0 = 456.0
H = W.frame([0.24, 0.50, 0.83], [-0.30, 0.83, -0.47])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

TOP = 1010.0
SUN = W.unit(Y * 0.80 + X * 0.60)


def lie(t, q):
    return Y * math.cos(t) + (X * math.cos(q) + Z * math.sin(q)) * math.sin(t)


FIELD = []
for _i, _n in enumerate((9, 13, 17, 20, 23, 25)):
    for _j in range(_n):
        FIELD.append((0.36 + 0.135 * _i, math.tau * (_j + 0.5 * (_i % 2)) / _n, _i))
BAD = 9 + 13 + 17 + 20 + 7
BOY = lie(FIELD[BAD][0] + 0.32, FIELD[BAD][1] + 0.05)


def mirror(w, k):
    t, q, i = FIELD[k]
    d = lie(t, q)
    K = 0.86 + 0.07 * i
    c = d * (G0 + 66 * K)
    aim = Y * TOP if k != BAD else BOY * (G0 + 95)
    v = W.unit(aim - c)
    n = W.unit(v + SUN)                                           # half way between the sun and the tower
    s = W.unit(np.cross(n, d) if np.linalg.norm(np.cross(n, d)) > 0.05 else np.cross(n, X))
    g = np.cross(s, n)
    w.part = "stand"
    w.plate(d * (G0 + 28 * K), s, d, (12, 12, 62 * K), W.BLUE)
    w.part = "mirror"
    hue = C if k == BAD else (A, B, A, B, A, B)[i]
    for x in range(3):
        for y in range(2):
            w.plate(c + (s * (x - 1) * 33 + g * (y - 0.5) * 42) * K, n, g, (31 * K, 8, 40 * K), hue if (x, y) != (1, 1) else W.BLUE)
    if k == BAD or (i >= 4 and k % 2 == 0) or (i == 2 and k % 3 == 0):  # the light itself
        w.part = "ray" if k != BAD else "wrong"
        far = np.linalg.norm(aim - c)
        m = max(3, int(far / 62))
        for j in range(m):
            x = 40 + (far - 95) * (j + 0.5) / m
            w.plate(c + v * x, n, v, (6 if k != BAD else 10, 6 if k != BAD else 10, (far - 95) / m * 0.72), C)


def tower(w):
    w.part = "tower"
    m = 15
    for i in range(m):
        y = G0 + 4 + (TOP - 70 - G0) * (i + 0.5) / m
        r = 46 - 16 * i / m
        n = 8
        for j in range(n):
            q = math.tau * (j + 0.5 * (i % 2)) / n
            o = X * math.cos(q) + Z * math.sin(q)
            w.plate(Y * y + o * r, o, Y, (math.tau * r / n * 0.92, 10, (TOP - 70 - G0) / m * 0.9), B if i % 5 == 4 else W.BLUE)
    w.part = "hot"                                                # where all the suns are
    for i in range(5):
        r = (44, 58, 62, 58, 44)[i]
        n = 12
        for j in range(n):
            q = math.tau * (j + 0.5 * (i % 2)) / n
            o = X * math.cos(q) + Z * math.sin(q)
            w.plate(Y * (TOP - 50 + 25 * i) + o * r, o, Y, (math.tau * r / n * 0.93, 13, 23), C)
    for i in range(26):
        d = np.asarray(W.fibonacci(26)[i], float)
        w.plate(Y * TOP + d * 104, np.cross(d, X + Z * 0.3), d, (7, 7, 44 if i % 2 else 28), C)


def cast(w):
    w.part = "people"
    f = W.unit(lie(*FIELD[BAD][:2]) - BOY)
    person(w, BOY * (G0 + 2), BOY, f, B, A, (1.7, 0.4), 1.5)
    w.part = "lolly"
    u, f = BOY, W.unit(f - BOY * (f @ BOY))
    s = np.cross(u, f)
    c = BOY * (G0 + 112) + f * 46 - s * 32
    w.plate(c, f, u, (7, 7, 44), W.BLUE)
    w.plate(c + u * 30, f, u, (23, 13, 17), A)
    for i in range(4):
        w.plate(c - u * (28 + 22 * i) + f * 4, f, u, (7, 7, 11), A)
    w.plate(W.unit(c) * (G0 + 6), u, f, (52, 8, 60), A)
    w.part = "people"                                             # and the ladder that did it
    b = lie(FIELD[BAD][0] + 0.10, FIELD[BAD][1] - 0.17)
    g = W.unit(np.cross(b, Y))
    e = np.cross(b, g)
    for z in (-1, 1):
        person(w, W.unit(b * G0 + g * z * 78) * (G0 + 2), b, g * (1 if z > 0 else -1), (A, C)[z > 0], (C, B)[z > 0], (0.9, 1.4), 1.2)
    w.part = "ladder"
    for z in (-1, 1):
        w.plate(b * (G0 + 74) + e * z * 15, b, g, (7, 9, 250), C)
    for i in range(9):
        w.plate(b * (G0 + 74) + g * (i - 4) * 27, b, e, (7, 7, 26), C)
    w.part = "people"
    for k in range(5):                                            # washing the mirrors never ends
        t, q, _ = FIELD[(14, 33, 52, 70, 90)[k]]
        d = lie(t + 0.07, q + 0.10)
        person(w, d * (G0 + 2), d, Y, (B, A, C)[k % 3], (C, B, A)[k % 3], (2.4, 1.0), 0.95)


def night(w):
    """The other side of the core has the tanks of hot salt, and the lights they keep on."""
    for k in range(6):
        q = math.tau * k / 6 + 0.3
        d = lie(2.30, q)
        s, f = W.tangent_pair(d)
        hue = (A, B, C)[k % 3]
        w.part = "tank"
        for i in range(4):
            for j in range(16):
                a = math.tau * (j + 0.5 * (i % 2)) / 16
                o = s * math.cos(a) + f * math.sin(a)
                w.plate(d * (G0 + 20 + 30 * i) + o * 78, o, d, (28, 10, 28), hue if i != 1 else W.BLUE)
        for i, (r, n) in enumerate(((66, 14), (40, 9), (14, 4))):
            for j in range(n):
                a = math.tau * j / n
                o = s * math.cos(a) + f * math.sin(a)
                w.plate(d * (G0 + 134 + 11 * i) + o * r, W.unit(d + o * 0.4), np.cross(d, o), (25, 8, math.tau * r / n * 0.9), hue if i != 1 else W.BLUE)
        w.part = "main"
        e = lie(2.30, q + math.tau / 6)
        for i in range(9):
            t = 0.20 + 0.60 * (i + 0.5) / 9
            p = W.unit(d * (1 - t) + e * t)
            w.plate(p * (G0 + 30), p, e - d, (17, 17, 36), C if i % 3 == 1 else W.BLUE)
    w.part = "town"
    for k in range(44):
        r = 0.10 + 0.075 * math.sqrt(k)
        d = lie(math.pi - r, 2.39996 * k)
        if r > 0.60:
            continue
        h = 30 + 22 * ((k * 0.618) % 1) * 2 + 46 * (1 - r / 0.6)
        s, f = W.tangent_pair(d)
        w.plate(d * (G0 + h / 2), s, d, (30, 30, h), (A, B, W.BLUE)[k % 3])
        w.plate(d * (G0 + h * 0.7) + s * 17, s, d, (12, 5, 12), C)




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    cast(w)
    tower(w)
    for k in range(len(FIELD)):
        mirror(w, k)
    night(w)
    core(w)
    land.first(w, "people", "lolly", "ladder", "hot", "mirror", "tower", "wrong", "stand", "ray", "tank", "main", "town", "core")
    beds(w, G0 - 4)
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




def at(t, q, r):
    return lie(t, q) * r


_Q = FIELD[BAD][1]
SHOTS = {
    "whole": look(X * 640 + Y * 700 + Z * 620, Y * 420, 100, Y),
    "field": look(at(1.06, 2.2, 640), Y * 860, 100, lie(0.9, 2.2)),
    "up": look(at(0.42, 4.0, 590), Y * 1000 + X * 20, 108, X),
    "down": look(Y * 1100 + X * 190 + Z * 150, lie(0.6, 3.9) * 420, 104, X),
    "lolly": look(BOY * 640 + W.unit(np.cross(BOY, Y)) * 230 - Y * 60, BOY * 545, 92, BOY),
    "town": look(-Y * 900 + X * 520, -Y * 480, 96, X),
}
PARTS = {"nucleus": "Lamp", "membrane": "Roots", "cytoplasm": ("Sunnyspell", "layers"), "sky": "Barometer"}
FLORA = [
    {"species": "QuiverTree", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.32},
    {"species": "Hoodia", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.32},
    {"species": "BarrelCactus", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.32},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 4), ("Swallow", "Space", 4), ("Beetle", "Mass", 3), ("Silkmoth", "Charge", 4))]
HIVES = []
