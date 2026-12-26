"""You can buy anything here except somewhere to stand.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "freshtoday"
SEED = 2927
NAME = "All of It Was Picked This Morning"
DESCRIPTION = "There is a market here with no ground under it. Everybody has come in a long thin boat with whatever they grow, and the canal goes right round the core with the houses standing over it on legs, so the boats go round and round and the shopping comes to you. One boat is nothing but melons, in a heap, with a small boy on top. One is all flowers. One is doing noodles, with steam, and has a queue, which in boats is a serious thing. An old man in the wrong lane is selling hats, and is wearing all of them. Fly down the water between the boats, and under the houses."
ORIGIN = {
    "maker": "gardeners, who got up at three",
    "today": "things here grow and get eaten and nobody has ever set out a stall",
    "needs": "a canal, long boats, and rather too many melons",
}
G0 = 456.0
R0 = 905.0
H = W.frame([0.30, 0.66, 0.69], [-0.50, 0.75, -0.44])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def bed(a):
    """The inside of a hoop round the core. (place, up, along, to the right)."""
    q = X * math.cos(a) + Z * math.sin(a)
    v = Z * math.cos(a) - X * math.sin(a)
    return q * R0, -q, v, Y


def water(w):
    w.part = "water"
    n = 116
    for i in range(n):
        a = math.tau * i / n
        c, u, v, s = bed(a)
        for j in range(7):
            if (i * 3 + j * 5) % 8 > 5:
                continue
            q = (j - 3) * 47
            lift = 7 * math.sin(i * 0.8 + j * 1.9)
            w.plate(c + s * q + u * lift, W.unit(u + v * 0.18 * math.cos(i * 0.8 + j)), v, (40, 7, math.tau * R0 / n * 0.90), A if (i + j) % 3 == 0 else W.BLUE)


def fruit(w, c, u, v, s, r, hue):
    for i in range(2):
        for j in range(5):
            a = math.tau * (j + 0.5 * i) / 5
            e = v * math.cos(a) + s * math.sin(a)
            n = W.unit(e + u * (0.75 if i else -0.35))
            w.plate(c + n * r, n, np.cross(n, u + e * 0.1), (r * 1.0, 6, r * 0.95), hue)
    w.plate(c + u * r * 1.02, u, v, (r * 0.8, 6, r * 0.8), W.BLUE)


def boat(w, a, q, way, load, hue, hat, k):
    c, u, v, s = bed(a)
    v, s = v * way, s * way
    c = c + Y * q + u * 14
    w.part = "boat"
    n = 11
    for i in range(n):
        t = (i - (n - 1) / 2) / (n / 2)
        half = 37 * (1 - abs(t) ** 2.6)
        up = 46 * abs(t) ** 3
        p = c + v * t * 158 + u * up
        for z in (-1, 1):
            w.plate(p + s * z * (half + 4) + u * 15, W.unit(s * z - u * 0.45), W.unit(v + u * 0.55 * t * abs(t)), (34, 8, 27), hue)
        if half > 9:
            w.plate(p, u, v, (half * 1.7, 8, 27), W.BLUE)
    w.part = "people"
    back = c - v * 112 + u * 30
    person(w, back, u, v, (B, C, A)[k % 3] if (B, C, A)[k % 3] != hue else W.BLUE, hat, (1.7, 0.4), 0.95)
    w.part = "oar"
    w.plate(back + s * 34 + u * 34 - v * 22, s, W.unit(-u * 1.0 - v * 0.55 + s * 0.25), (7, 7, 132), W.BLUE)
    w.part = "load"
    if load == "melon":
        for i in range(3):
            for j in range((4, 3, 2)[i]):
                for z in ((-0.5, 0.5), (0,), (0,))[i]:
                    fruit(w, c + v * ((j - (3, 2, 1)[i] / 2) * 45) + s * z * 44 + u * (26 + 34 * i), u, v, s, 19, B if (i + j) % 3 else A)
        w.part = "people"
        person(w, c + u * 118, u, v, C, A, (2.7, 0.3), 0.62)
    elif load == "flower":
        for i in range(22):
            b = 2.39996 * i
            x = math.sqrt((i + 0.5) / 22)
            p = c + v * 84 * x * math.cos(b) + s * 32 * x * math.sin(b) + u * (24 + 34 * (1 - x * x))
            g = W.unit(u + v * 0.6 * x * math.cos(b) + s * 0.8 * x * math.sin(b))
            w.plate(p, W.tangent_pair(g)[0], g, (4, 4, 34), B)
            e1, e2 = W.tangent_pair(g)
            for j in range(5):
                y = math.tau * j / 5
                e = e1 * math.cos(y) + e2 * math.sin(y)
                w.plate(p + g * 20 + e * 9, W.unit(g - e * 0.5), W.unit(e + g * 0.5), (9, 4, 14), (C, A, C)[i % 3])
    elif load == "noodle":
        for i in range(2):
            for j in range(9):
                y = math.tau * (j + 0.5 * i) / 9
                e = v * math.cos(y) + s * math.sin(y)
                w.plate(c + v * 12 + e * (30 + 5 * i) + u * (22 + 25 * i), e, u, (20, 7, 24), C)
        for i in range(5):
            y = 1.3 * i
            w.plate(c + v * (12 + 11 * math.cos(y)) + s * 11 * math.sin(y) + u * (72 + 29 * i), s, W.unit(u + v * 0.5 * math.sin(y)), (11, 6, 28), W.BLUE)
        for z in (-1, 1):                                          # an awning
            w.plate(c + v * (12 + 62 * z) + u * 62, v, u, (7, 7, 92), W.BLUE)
    elif load == "hat":
        for i in range(7):
            y = u * (142 + 11 * i)
            for j in range(7):
                b = math.tau * j / 7
                e = v * math.cos(b) + s * math.sin(b)
                w.plate(back + y + e * 21, W.unit(u + e * 0.35), np.cross(u, e), (17, 4, 16), (C, W.BLUE, A)[i % 3])
        for j in range(8):
            p = c + v * (j // 2 * 38 - 48) + s * (17 if j % 2 else -17) + u * 25
            for i in range(6):
                b = math.tau * i / 6
                e = v * math.cos(b) + s * math.sin(b)
                w.plate(p + e * 11, W.unit(u + e * 0.7), np.cross(u, e), (15, 4, 12), (C, A, B)[j % 3])
    else:
        for j in range(4):
            p = c + v * (j * 40 - 56) + u * 24
            for z in (-1, 1):
                w.plate(p + s * z * 17, s, v, (24, 6, 33), W.BLUE)
                w.plate(p + v * z * 16, v, s, (24, 6, 30), W.BLUE)
            for i in range(4):
                fruit(w, p + v * (8 if i % 2 else -8) + s * (8 if i > 1 else -8) + u * 16, u, v, s, 6, (C, A, B)[(j + k) % 3])


BOATS = [("melon", 0.35, -70, 1), ("fruit", 0.82, 60, -1), ("flower", 1.32, -62, 1), ("noodle", 1.95, -14, 1), ("fruit", 2.36, 88, -1), ("fruit", 2.40, -100, 1), ("hat", 3.02, 64, 1),
         ("melon", 3.48, -66, 1), ("fruit", 3.86, 56, -1), ("flower", 4.36, 78, -1), ("fruit", 4.44, -84, 1), ("noodle", 5.02, 20, -1), ("fruit", 5.44, -92, 1), ("melon", 5.86, 66, -1)]


def houses(w):
    """On legs, down both sides, leaning over to look."""
    for k in range(12):
        a = math.tau * (k + 0.5) / 12
        z = 1 if k % 2 else -1
        c, u, v, s = bed(a)
        c = c + s * z * 236
        hue = (B, A, C)[(k // 2) % 3]
        w.part = "leg"
        for x in (-1, 1):
            for y in (-1, 1):
                for i in range(2):
                    w.plate(c + v * x * 62 + s * y * 48 + u * (i * 50 - 10), v, u, (10, 10, 48), W.BLUE)
        w.part = "house"
        f = c + u * 92
        for y in range(-1, 2):
            w.plate(f + s * y * 40, u, v, (37, 9, 164), W.BLUE)
        for x in (-1, 1):
            for i in range(2):
                for y in (-1, 1):
                    w.plate(f + v * x * 72 + s * y * 26 + u * (25 + 40 * i), v * x, u, (48, 8, 38), hue)
        for i in range(2):
            for x in (-1, 0, 1):
                w.plate(f + s * z * 54 + v * x * 48 + u * (25 + 40 * i), s, u, (45, 8, 38), hue)
                if x or i:
                    w.plate(f - s * z * 54 + v * x * 48 + u * (25 + 40 * i), s, u, (45, 8, 38), hue if (x or i == 0) else C if hue != C else A)
        for y in (-1, 1):
            for i in range(2):
                w.plate(f + s * y * (66 - 38 * i) + u * (92 + 24 * i), W.unit(u + s * y * 0.7), v, (43, 8, 196), C if hue != C else B)
        w.part = "people"
        if k % 3 == 0:
            person(w, f - s * z * 88 + u * 2, u, -s * z, (A, C, B)[k % 3], B, (0.3, 2.5), 0.8)


def boats(w):
    for k, (load, a, q, way) in enumerate(BOATS):
        boat(w, a, q, way, load, (C, A, B)[k % 3], (A, C, W.BLUE)[k % 3], k)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    boats(w)
    houses(w)
    water(w)
    core(w)
    land.first(w, "people", "load", "boat", "oar", "house", "leg", "water", "core")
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


def on(a, h, q=0.0):
    c, u, v, s = bed(a)
    return c + u * h + s * q


SHOTS = {
    "whole": look(Y * 900 + X * 520, X * 60, 98, X),
    "melons": look(on(0.05, 170, -170), on(0.36, 60, -60), 88, bed(0.2)[1]),
    "noodles": look(on(1.66, 150, 90), on(1.96, 60, 0), 90, bed(1.8)[1]),
    "hats": look(on(3.34, 180, 150), on(3.0, 100, 60), 88, bed(3.1)[1]),
    "along": look(on(4.1, 120, 0), on(4.7, 40, 0), 100, bed(4.1)[1]),
    "flowers": look(on(1.02, 190, 60), on(1.33, 40, -62), 88, bed(1.2)[1]),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Cutlery", "cytoplasm": ("Spoon", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Calla", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Cattail", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Space", 5), ("Spoonbill", "Time", 3), ("Firefly", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []
