"""You would never know, from up here.
"""
import math

import numpy as np

import land
import world as W

KEY = "aboveitall"
SEED = 2309
NAME = "It Is Lovely Up Here"
DESCRIPTION = "Down on the core it is raining on a small town, and everybody is out in it with an umbrella. Then there is a lid of cloud. Ten tall buildings go up through it, and on the roofs the sun is out, there are deckchairs and parasols, and nobody has any idea. One or two people have gone out on it in a boat. Drop through a hole in the cloud to go from one to the other. On one roof somebody is watering the flowers, over the edge, and will not be told."
ORIGIN = {
    "maker": "a town, and then some taller buildings",
    "today": "the weather here is the same for everybody",
    "needs": "a cloud with a good solid top",
}
G0 = 442.0
H = W.frame([0.26, 0.52, 0.81], [0.90, -0.43, -0.02])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS                                                # wet, built, sunny
LID = 742.0
TALL = [W.unit(H @ np.array(d)) for d in W.fibonacci(10)]
HOLES = [W.unit(H @ np.array(d)) for d in ((0.1, 0.95, 0.35), (-0.85, 0.2, -0.5), (0.8, -0.5, 0.1), (-0.1, -0.7, 0.75), (0.15, 0.35, -0.95), (-0.75, 0.65, 0.5))]


def turn(v, k, a):
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * (k @ v) * (1 - math.cos(a))


def axes(k):
    u = TALL[k]
    s, f = W.tangent_pair(u)
    return u, turn(s, u, 0.9 * k), turn(f, u, 0.9 * k)


def top(k):
    return 930 + 26 * (k % 4)


def away(d, places):
    return min(math.acos(max(-1, min(1, float(d @ v)))) for v in places)


def lump(d):
    """How the cloud rolls."""
    a, b, c = d @ X, d @ Y, d @ Z
    return 27 * (math.sin(7 * a + 2 * b) + math.sin(8 * b - 3 * c) + math.sin(6.5 * c + 4 * a)) + 13 * math.sin(17 * a + 5 * c) * math.sin(15 * b)


def cloud(w):
    w.part = "cloud"
    m = 46
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = LID * math.cos(lat)
        n = max(5, round(math.tau * r / 58))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            f = lambda b, s: (lambda d: d * (LID + lump(d)))(Y * math.sin(b) + (X * math.cos(s) + Z * math.sin(s)) * math.cos(b))
            c = f(lat, q)
            d = W.unit(c)
            hole = away(d, HOLES)
            if hole < 0.27 + 0.03 * math.sin(9 * q + 4 * lat) or away(d, TALL) < 0.115:
                continue
            a, b = f(lat + 0.02, q) - f(lat - 0.02, q), f(lat, q + 0.02) - f(lat, q - 0.02)
            u = W.unit(np.cross(a, b))
            u = u if u @ c > 0 else -u
            rim = hole < 0.35
            w.plate(c, u, b, (math.pi * LID / m * 0.95, 15, 56), C if rim else W.BLUE)


def town(w):
    """The wet part."""
    w.part = "street"
    m = 24
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 72))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            w.plate(d * (G0 - 14), d, t, (math.pi * G0 / m * 0.93, 9, math.tau * r / n * 0.93), A if (2 * i + 3 * j) % 7 == 0 else W.BLUE)
            if (3 * i + 5 * j) % 7 == 0 and away(d, TALL) > 0.2:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    rng = np.random.default_rng(SEED)
    k = 0
    for d in W.fibonacci(86):
        d = W.unit(H @ np.array(d))
        if away(d, TALL) < 0.21:
            continue
        k += 1
        s, f = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        s, f = turn(s, d, a), turn(f, d, a)
        if k % 3:                                                # a house
            w.part = "house"
            tall = 40 + 13 * (k % 3) + 9 * (k % 4)
            p = d * (G0 - 6)
            for x in (-1, 1):
                w.plate(p + s * x * 27 + d * tall / 2, s, d, (62, 8, tall), B if k % 2 else W.BLUE)
                w.plate(p + f * x * 27 + d * tall / 2, f, d, (44, 8, tall), W.BLUE)
                w.plate(p + s * x * 17 + d * (tall + 14), W.unit(d + s * x * 0.85), f, (46, 7, 74), B)
            w.plate(p + f * 33 + d * tall * 0.6, f, d, (13, 4, 16), C)
        else:                                                    # somebody, and an umbrella
            w.part = "wet"
            K = 1.0
            p = d * (G0 - 6)
            person(w, p, d, f, W.TEAMS[k // 3 % 2], W.BLUE, (0.3, 2.3), K)
            brolly(w, p + d * 128 + s * 18, d, s, f, 46, A if k // 3 % 2 else B)
            w.plate(p + d * 100 + s * 24, s, d, (4, 4, 48), W.BLUE)
    w.part = "rain"
    for i, d in enumerate(W.fibonacci(430)):
        d = W.unit(H @ np.array(d))
        if away(d, HOLES) < 0.33 or away(d, TALL) < 0.17:
            continue
        for j in range(2):
            h = 585 + 74 * j + 30 * math.sin(i * 2.4 + j)
            slant = W.unit(d + W.tangent_pair(d)[0] * 0.22)
            w.plate(d * h, W.tangent_pair(d)[1], slant, (4, 4, 48), A)


def brolly(w, c, u, s, f, r, hue):
    for i in range(8):
        a = math.tau * i / 8
        g = s * math.cos(a) + f * math.sin(a)
        w.plate(c + g * r * 0.62 - u * r * 0.17, W.unit(u + g * 0.5), W.unit(g - u * 0.5), (r * 0.40, 4, r * 0.66), hue if i % 2 else W.BLUE)
    w.plate(c + u * 2, u, s, (r * 0.44, 4, r * 0.44), hue)


def chair(w, p, u, f, hue, K=1.0):
    s = np.cross(u, f)
    P = lambda a, b, c: p + (s * a + f * b + u * c) * K
    for i in range(6):
        t = (i + 0.5) / 6
        v = W.unit(f * 74 + u * 122 * (t - 0.32))
        w.plate(P(0, -34 + 74 * t, 12 + 61 * (t - 0.32) ** 2 * 2), np.cross(v, s), v, (36 * K, 3 * K, 12.5 * K), hue if i % 2 else W.BLUE)
    w.plate(P(0, 6, 30), W.unit(u - f * 0.5), W.unit(f + u * 0.6), (22 * K, 11 * K, 30 * K), hue)
    w.plate(P(0, -21, 24), u, f, (19 * K, 9 * K, 28 * K), W.BLUE)
    w.plate(P(0, 25, 51), W.unit(u - f * 0.4), s, (15 * K, 15 * K, 15 * K), W.BLUE)


def towers(w):
    for k in range(10):
        u, s, f = axes(k)
        high = top(k)
        half = 47 + 3 * (k % 3)
        w.part = "tower"
        n = 13
        step = (high - G0 + 8) / n
        for j in range(n):
            h = G0 - 8 + step * (j + 0.5)
            for g, t in ((s, f), (-s, f), (f, s), (-f, s)):
                for x in (-1, 0, 1):
                    lit = (j * 3 + x + k) % 5 == 0
                    w.plate(u * h + g * half + t * x * half * 0.62, g, u, (half * 0.60, 8, step * 0.94), (C if lit and h > LID else (A if lit else W.BLUE)) if x == 0 else (B if (j + k) % 2 else W.BLUE))
        w.part = "roof"
        P = lambda a, b, c: u * (high + 6) + s * a + f * b + u * c
        for x in (-1, 0, 1):
            w.plate(P(x * half * 0.72, 0, 0), u, f, (half * 0.7, 9, half * 2.3), C)
        w.part = "sun"
        if k == 3:                                               # the one who will not be told
            person(w, P(-half + 4, 0, 6), u, -s, C, A, (1.5, 1.1), 1.25)
            c = P(-half - 40, 0, 86)
            w.plate(c, f, W.unit(-s - u * 0.4), (26, 24, 34), A)
            w.plate(c - s * 30 - u * 6, f, W.unit(-s - u * 0.7), (8, 8, 36), A)
            for i in range(11):
                for x in (-1, 0, 1):
                    w.plate(c - s * (50 + 20 * math.sqrt(i + 1) + 3 * x) - u * (24 + 30 * i) + f * x * (7 + 1.6 * i), f, W.unit(-u - s * 0.4 / (i + 1)), (6, 5, 25), A)
            for i in range(5):
                w.plate(P(half - 16, -44 + 22 * i, 16), s, f, (18, 18, 20), B)
                w.plate(P(half - 16, -44 + 22 * i, 38), u, f, (16, 16, 16), C if i % 2 else A)
        else:
            chair(w, P(-20 if k % 2 else 18, -6, 6), u, f, C, 1.15)
            q = P(24 if k % 2 else -24, 26, 6)
            w.plate(q + u * 54, s, u, (6, 6, 104), W.BLUE)
            brolly(w, q + u * 112, u, s, f, 62, C)
            if k % 3 == 1:                                       # and a jug of something
                w.plate(P(-30 if k % 2 else 34, -36, 18), u, f, (26, 20, 26), B)
                w.plate(P(-30 if k % 2 else 34, -36, 37), u, f, (12, 14, 12), A)


def boats(w):
    """If it will hold a deckchair."""
    w.part = "boat"
    for k, d in enumerate(((0.55, 0.45, -0.70), (-0.35, -0.95, -0.1), (0.75, 0.55, 0.55), (-0.95, -0.25, 0.3))):
        d = W.unit(H @ np.array(d))
        s, f = axes(k)[1:]
        f = W.unit(f - d * (f @ d))
        s = np.cross(d, f)
        c = d * (LID + lump(d) + 26)
        P = lambda a, b, h: c + s * a + f * b + d * h
        for i in range(7):
            q = (i + 0.5) / 7 * 2 - 1
            wide = 26 * (1 - abs(q) ** 2.6) + 3
            for x in (-1, 1):
                w.plate(P(x * wide, q * 74, 10 + 9 * q * q), W.unit(s * x - d * 0.45), W.unit(f - s * x * 0.9 * q * abs(q) ** 0.6), (24, 6, 21), C if i % 2 else B)
        person(w, P(0, 4, 2), d, -f, A, C, (1.4, 1.4), 1.0)
        for x in (-1, 1):
            v = W.unit(s * x - d * 0.24 - f * 0.25)
            w.plate(P(x * 66, -14, 36), f, v, (6, 6, 84), W.BLUE)
            w.plate(P(x * 116, -26, 22), f, v, (15, 5, 34), C)


def shafts(w):
    """What comes in at the holes."""
    w.part = "shaft"
    for k, d in enumerate(HOLES):
        s, f = W.tangent_pair(d)
        for i in range(12):
            a = math.tau * i / 12
            g = s * math.cos(a) + f * math.sin(a)
            for j in range(4):
                h = 500 + 58 * j
                if away(W.unit(d * h + g * 130), TALL) < 0.17:
                    continue
                w.plate(d * h + g * (112 + 9 * j), g, W.unit(d * 58 + g * 9), (7, 4, 50), C)


def build(w):
    towers(w)
    town(w)
    boats(w)
    cloud(w)
    shafts(w)
    land.first(w, "sun", "boat", "roof", "wet", "house", "tower", "cloud", "street", "shaft", "rain")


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




def roof(k, a, b, c):
    u, s, f = axes(k)
    return u * (top(k) + c) + s * a + f * b


SHOTS = {
    "whole": look(HOLES[1] * 1130 + X * 60, X * 0.0, 96, Y),
    "roof": look(roof(1, 210, 250, 130), roof(1, 0, 0, 30), 82, TALL[1]),
    "told": look(roof(3, -330, 250, 60), roof(3, -40, 0, 0), 84, TALL[3]),
    "hole": look(HOLES[3] * 900 + W.tangent_pair(HOLES[3])[0] * 150, HOLES[3] * 470 - W.tangent_pair(HOLES[3])[0] * 40, 90, W.tangent_pair(HOLES[3])[1]),
    "wet": look(HOLES[1] * 560 + W.tangent_pair(HOLES[1])[0] * 160, HOLES[1] * 500 - W.tangent_pair(HOLES[1])[0] * 260, 92, HOLES[1]),
    "boat": look(W.unit(H @ np.array((0.55, 0.45, -0.70))) * 910 + axes(0)[1] * 250 + axes(0)[2] * 120, W.unit(H @ np.array((0.55, 0.45, -0.70))) * 780, 88, H @ np.array((0.55, 0.45, -0.70))),
}
PARTS = {"nucleus": "Village", "membrane": "Labyrinths", "cytoplasm": ("Gull", "streams"), "sky": "Edge"}
FLORA = [
    {"species": "Foxglove", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Cattail", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3), ("Silkmoth", "Time", 3))]
HIVES = []
