"""The rest of the inscription is under the postcards.
"""
import math

import numpy as np

import land
import world as W

KEY = "lookonmyworks"
SEED = 2293
NAME = "The Rest of Him Is Somewhere"
DESCRIPTION = "Sand, all the way round, and standing in it two enormous legs with nobody on top of them. The head is over there, half under a dune, still looking displeased. A hand is farther on, holding what is left of a stick. There was a city here, and there is an avenue of columns with nothing at the end of it. The sand has been moving in for a very long time. Somebody has set up a table and is selling postcards."
ORIGIN = {
    "maker": "a king who wanted to be remembered, and then the wind",
    "today": "nothing here has been left alone long enough to be forgotten",
    "needs": "stone, sand, and a great deal of time",
}
G0 = 456.0
H = W.frame([0.44, 0.86, 0.26], [0.86, -0.48, 0.16])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is where the legs are
A, B, C = W.TEAMS                                                # what grows and what is new, his jewellery, sand and stone
LEGS = Y
FACE = W.unit(X * 0.94 + Y * 0.42 + Z * 0.10)
FIST = W.unit(-X * 0.80 + Y * 0.30 - Z * 0.62)
ROAD = W.unit(Z * 0.95 + Y * 0.30 + X * 0.1)
PLACES = ((LEGS, 0.62), (FACE, 0.42), (FIST, 0.26), (ROAD, 0.52))


def turn(v, k, a):
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * (k @ v) * (1 - math.cos(a))


def sand(d):
    """How high the dunes stand in the direction d. They go round Z, steep on the far side, and lie down where something stands."""
    b = math.asin(max(-1, min(1, float(d @ Z))))
    q = math.atan2(d @ Y, d @ X)
    p = 9 * (q + 0.22 * math.sin(3 * b + 2 * q) + 0.10 * math.sin(7 * b - q)) / math.tau
    t = p % 1
    k = math.floor(p) % 9
    rise = 0.5 - 0.5 * math.cos(math.pi * t / 0.74) if t < 0.74 else (1 - (t - 0.74) / 0.26) ** 1.2
    tall = (104 + 44 * math.sin(2.6 * b + 2.1 * k)) * math.cos(b) ** 0.6 * rise
    for c, wide in PLACES:
        a = math.acos(max(-1, min(1, float(d @ c))))
        tall *= min(1, max(0.12, (a / wide) ** 2.2))
    return G0 + 6 + tall


def dunes(w):
    """Long lines of sand, laid along the brinks."""
    w.part = "sand"
    m, n = 46, 72
    f = lambda b, q: (lambda d: d * sand(d))(Z * math.sin(b) + (X * math.cos(q) + Y * math.sin(q)) * math.cos(b))
    for j in range(m):
        b = -math.pi / 2 + math.pi * (j + 0.5) / m
        k = n if math.cos(b) > 0.55 else (n // 2 if math.cos(b) > 0.24 else n // 6)
        for i in range(k):
            q = math.tau * (i + 0.5) / k
            c = f(b, q)
            along, over = f(b + 0.034, q) - f(b - 0.034, q), f(b, q + math.pi / k) - f(b, q - math.pi / k)
            u = W.unit(np.cross(along, over))
            u = u if u @ c > 0 else -u
            d = W.unit(c)
            brink = sand(d) > max(sand(W.unit(f(b, q + 0.09))), sand(W.unit(f(b, q - 0.09)))) and sand(d) > G0 + 60
            w.plate(c - u * 5, u, along, (np.linalg.norm(over) * 0.80, 7, np.linalg.norm(along) * 0.98), A if brink else W.BLUE)
            if (3 * i + 5 * j) % 41 == 0:
                w.sow(c, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def drum(w, c, u, r, h, n, hue, thick=11, off=0.0, r2=None):
    s, f = W.tangent_pair(u)
    r2 = r if r2 is None else r2
    for i in range(n):
        a = math.tau * (i + off) / n
        g = s * math.cos(a) + f * math.sin(a)
        v = W.unit(u * h + g * (r2 - r))
        w.plate(c + g * (r + r2) / 2, W.unit(np.cross(np.cross(u, g), v)), v, (math.tau * (r + r2) / 2 / n * 0.95, thick, h * 0.95), hue(i) if callable(hue) else hue)


def legs(w):
    """Both of them, as far as just over the knee."""
    u = LEGS
    f = W.unit(X - u * (X @ u))
    s = np.cross(u, f)
    base = u * 472
    P = lambda x, y, z: base + s * x + f * y + u * z
    w.part = "leg"
    for x in range(-2, 3):                                       # what they stand on, with the writing
        for y in range(-2, 3):
            w.plate(P(x * 82, y * 70 + 20, 26), u, f, (78, 12, 66), B)
    for x in range(-3, 4):
        w.plate(P(x * 58, 192, 4), f, u, (55, 12, 44), B if x % 2 else W.BLUE)
    shape = ((60, 0), (56, 40), (66, 84), (82, 134), (88, 186), (80, 238), (68, 284), (74, 326), (84, 372), (92, 420), (95, 462))
    rng = np.random.default_rng(5)
    for m in (-1, 1):
        for j, ((r, h), (r2, h2)) in enumerate(zip(shape, shape[1:])):
            if m > 0 and j > 8:
                continue                                         # one broke lower than the other
            n = 14
            c = P(m * 108, -26 - (26 if 2 < j < 6 else 10), 46 + (h + h2) / 2)
            s1, f1 = s, f
            for i in range(n):
                a = math.tau * (i + 0.5 * (j % 2)) / n
                g = s1 * math.cos(a) + f1 * math.sin(a)
                last = j == (8 if m > 0 else 9)
                tall = (h2 - h) * (rng.uniform(0.45, 1.5) if last else 0.95)
                v = W.unit(u * (h2 - h) + g * (r2 - r))
                band = j in (0, 6)
                w.plate(c + g * (r + r2) / 2 + u * (tall - (h2 - h) * 0.95) / 2, W.unit(np.cross(np.cross(u, g), v)), v, (math.tau * (r + r2) / 2 / n * 0.95, 13, tall), B if band else C)
        for i in range(3):                                       # the foot
            w.plate(P(m * 108, 44 + 34 * i, 66 - 9 * i), W.unit(u + f * 0.25), s, (36, 62 - 16 * i, 104 + 5 * i), C)
        for i in range(5):
            q = i if m > 0 else 4 - i
            w.plate(P(m * 108 + (i - 2) * 23, 158 - 4 * abs(q - 1), 48), W.unit(u + f * 0.2), f, (20, 24, 52 if q else 60), C)
            w.plate(P(m * 108 + (i - 2) * 23, 181 - 4 * abs(q - 1), 60), W.unit(u + f * 0.5), f, (13, 5, 14), W.BLUE)
        for i in range(4):                                       # his sandal straps
            w.plate(P(m * 108, 48 + 30 * i, 98 - 13 * i), W.unit(u + f * 0.4), s, (10, 8, 112), B)


def pose():
    """(where the head lies, the way he is looking, the top of it)"""
    s0, f0 = W.tangent_pair(FACE)
    out = W.unit(FACE * 0.74 + s0 * 0.67)
    up = f0 * 0.86 - s0 * 0.34 + FACE * 0.38
    return FACE * 540, out, W.unit(up - out * (up @ out))


def head(w):
    """On its side, more or less, and not at all pleased."""
    c0, out, up = pose()
    t = np.cross(up, out)
    RX, RY, RZ = 138.0, 158.0, 190.0

    def skin(a, b):
        g = t * math.cos(b) * math.sin(a) * RX + out * math.cos(b) * math.cos(a) * RY + up * math.sin(b) * RZ
        n = W.unit(t * math.cos(b) * math.sin(a) / RX + out * math.cos(b) * math.cos(a) / RY + up * math.sin(b) / RZ)
        return c0 + g, n

    def put(a, b, h, size, hue, twist=0.0):
        p, n = skin(a, b)
        if np.linalg.norm(p) < sand(W.unit(p)) - 4:
            return
        e = W.unit(np.cross(up, n))
        w.plate(p + n * h, n, turn(e, n, twist), size, hue)

    w.part = "face"
    for x in (-1, 1):
        put(x * 0.37, 0.22, 24, (26, 30, 88), C, x * 0.24)       # brows, down in the middle
        put(x * 0.37, 0.04, 8, (34, 14, 70), W.BLUE)                  # eyes
        put(x * 0.35, 0.05, 19, (24, 8, 24), B)
        put(x * 0.14, -0.23, 18, (17, 18, 22), C)
        put(x * 0.24, -0.52, 13, (22, 18, 58), B, x * 0.42)      # the sneer
        put(x * 0.52, -0.66, 8, (14, 12, 48), W.BLUE, -x * 0.9)
    for i in range(4):
        put(0, 0.13 - 0.095 * i, 14 + 9 * i, (23, 22 + 6 * i, 22 + 4 * i), C)
    put(0, -0.56, 13, (20, 18, 48), B)
    put(0, -0.88, 12, (40, 20, 62), C)
    w.part = "head"
    m = 15
    for j in range(m):
        b = -1.25 + 2.7 * (j + 0.5) / m
        r = math.cos(b)
        n = max(5, round(26 * r))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            put(a, b, -8, (2.7 * RZ / m * 0.92, 10, math.tau * RX * 1.05 * r / n * 0.93), C)
    w.part = "crown"
    for i in range(22):
        a = math.tau * i / 22
        put(a, 0.62, 12, (34, 14, 38), B)
        put(a, 0.76, 34 if i % 2 else 26, (62 if i % 2 else 34, 12, 26), B if i % 2 else W.BLUE)


def fist(w):
    """A hand, and most of a sceptre."""
    d = FIST
    s, f = W.tangent_pair(d)
    v = W.unit(d + s * 0.35)
    f = W.unit(f - v * (f @ v))
    s = np.cross(f, v)
    c = d * 560
    w.part = "fist"
    for i in range(4):                                           # fingers, going round
        z = -57 + 38 * i
        for q in range(5):
            a = -0.5 + 0.86 * q
            g = f * math.cos(a) + s * math.sin(a)
            w.plate(c + v * z + g * 62, g, np.cross(v, g), (35, 28, 50), C if q != 2 else W.BLUE)
        if i == 2:
            for q in range(6):
                a = 0.7 + 0.12 * q
                g = f * math.cos(a) + s * math.sin(a)
                w.plate(c + v * z + g * 82, g, np.cross(v, g), (30, 12, 9), B)
    for q in range(3):
        a = 3.5 + 0.55 * q
        g = f * math.cos(a) + s * math.sin(a)
        w.plate(c + g * 60, g, v, (36, 30, 150), C)
    w.plate(c + v * 92 + f * 26, v, s, (34, 30, 78), C)
    w.part = "stick"
    for j in range(8):
        drum(w, c + v * (-150 + 62 * j), v, 21, 60, 6, B if j % 3 else W.BLUE, 8, 0.5 * (j % 2))
    for q in range(8):
        a = math.tau * q / 8
        g = f * math.cos(a) + s * math.sin(a)
        w.plate(c + v * 356 + g * 32, W.unit(g + v * 0.1), W.unit(v + g * 0.5), (20, 9, 52), B)
        w.plate(c + v * 400 + g * 32, W.unit(g - v * 0.1), W.unit(v - g * 0.6), (18, 9, 46), B)
    for q in range(7):                                           # his wrist goes under
        for i in range(10):
            a = math.tau * (i + 0.5 * (q % 2)) / 10
            back = W.unit(-f * 0.9 - v * 0.45)
            e1, e2 = W.tangent_pair(back)
            g = e1 * math.cos(a) + e2 * math.sin(a)
            p = c + back * (72 + 30 * q) + g * 52
            if np.linalg.norm(p) > sand(W.unit(p)) - 10:
                w.part = "fist"
                w.plate(p, g, back, (31, 10, 28), B if q in (1, 2) else C)


def avenue(w):
    w.part = "column"
    way = W.unit(LEGS - ROAD * (LEGS @ ROAD))
    side = np.cross(ROAD, way)
    rng = np.random.default_rng(9)
    for k in range(7):
        for m in (-1, 1):
            a = -0.60 + 0.20 * k
            d = W.unit(ROAD * math.cos(a) + way * math.sin(a) + side * m * 0.24)
            high = int(rng.choice([2, 3, 5, 8, 8]))
            p = d * (sand(d) - 6)
            for j in range(high):
                drum(w, p + d * (16 + 31 * j) + side * rng.normal() * 2, d, 26 - 0.8 * j, 30, 8, W.BLUE, 9, 0.5 * (j % 2))
            if high == 8:
                for j in range(2):
                    w.plate(p + d * (272 + 17 * j), d, side, (62 + 14 * j, 15, 62 + 14 * j), B if j else C)
            elif k % 2:                                          # and the rest of it, lying down
                lie = W.unit(side * m + way * rng.uniform(-0.6, 0.6))
                lie = W.unit(lie - d * (lie @ d))
                for j in range(4):
                    q = p + lie * (72 + 36 * j)
                    q = W.unit(q) * (sand(W.unit(q)) + 10)
                    drum(w, q, turn(lie, d, 0.12 * j), 24, 30, 8, W.BLUE, 9)


def stall(w):
    """Three for the price of two."""
    u0 = W.unit(LEGS + X * 0.60 + Z * 0.20)
    p = u0 * sand(u0)
    f = W.unit(LEGS - u0 * (LEGS @ u0))
    s = np.cross(u0, f)
    K = 1.35
    P = lambda x, y, z: p + (s * x + f * y + u0 * z) * K
    w.part = "stall"
    w.plate(P(0, 0, 40), u0, s, (44 * K, 6 * K, 130 * K), A)
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(P(x * 56, y * 16, 18), f, u0, (6 * K, 6 * K, 34 * K), W.BLUE)
    for i in range(6):
        w.plate(P(-50 + 20 * i, 6, 53), W.unit(f + u0 * 0.6), s, (18 * K, 3 * K, 15 * K), W.TEAMS[i % 3])
    w.plate(P(66, -20, 74), f, u0, (6 * K, 6 * K, 148 * K), W.BLUE)
    for i in range(10):                                          # the umbrella
        a = math.tau * i / 10
        g = s * math.cos(a) + f * math.sin(a)
        w.plate(P(66, -20, 137) + g * 52 * K - u0 * 9 * K, W.unit(u0 + g * 0.45), W.unit(g - u0 * 0.45), (28 * K, 4 * K, 50 * K), A if i % 2 else W.BLUE)
    w.plate(P(66, -20, 146), u0, f, (44 * K, 5 * K, 44 * K), A)
    person(w, P(4, -42, 0), u0, f, A, C, (1.5, 0.4), 1.5)
    for i, (x, y) in enumerate(((-150, 150), (-96, 172), (150, 120))):
        q = W.unit(P(x, y, 0))
        person(w, q * sand(q), q, LEGS * 900 - q * 456, A, W.BLUE, (2.2, 2.2) if i else (0.4, 1.6), 1.35)


def build(w):
    legs(w)
    head(w)
    fist(w)
    avenue(w)
    stall(w)
    dunes(w)
    land.first(w, "stall", "face", "stick", "fist", "crown", "leg", "head", "column", "sand")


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
    "whole": look(LEGS * 720 + X * 820 + Z * 260, LEGS * 480 - X * 60, 92, LEGS),
    "legs": look(LEGS * 560 + X * 560 - Z * 170, LEGS * 760, 92, LEGS),
    "head": look(pose()[0] + pose()[1] * 480 + FACE * 60, pose()[0], 78, W.unit(FACE + pose()[2])),
    "hand": look(FIST * 860 + Y * 420 + X * 160, FIST * 600, 84, FIST),
    "avenue": look(W.unit(ROAD - Y * 0.95) * 790, W.unit(ROAD + Y * 0.55) * 590, 88, ROAD),
    "stall": look(W.unit(LEGS + X * 1.0 + Z * 0.55) * 660, W.unit(LEGS + X * 0.52 + Z * 0.12) * 580, 88, W.unit(LEGS + X * 0.7)),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Ivy", "cytoplasm": ("Tomb", "streams"), "sky": "Whichwayisit"}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Blowball", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Space", 4), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Silkmoth", "Time", 3))]
HIVES = []
